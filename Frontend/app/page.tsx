"use client";

import { FormEvent, useEffect, useRef, useState } from "react";
import DocumentManager from "@/components/DocumentManager";
import NewConversationModal from "@/components/NewConversationModal";
import {
  Conversation,
  createConversation,
  getConversations,
  getConversationMessages,
} from "@/services/conversationService";
import Link from "next/link";

type Source = {
  filename: string | null;
  page_number: number | null;
};

type Message = {
  id: number;
  role: "user" | "assistant";
  content: string;
  sources?: Source[];
};

export default function Home() {
  const [status, setStatus] = useState("");
  const [healthLoading, setHealthLoading] = useState(true);
  const [error, setError] = useState("");
  const [question, setQuestion] = useState("");
  const [messages, setMessages] = useState<Message[]>([]);
  const [chatLoading, setChatLoading] = useState(false);
  const [chatError, setChatError] = useState("");
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const textareaRef = useRef<HTMLTextAreaElement>(null);
  const messageIdRef = useRef(0);
  const [conversations, setConversations] = useState<Conversation[]>([]);
  const [activeConversationId, setActiveConversationId] = useState<
    string | null
  >(null);
  const [showNewChatModal, setShowNewChatModal] = useState(false);
  const [messagesLoading, setMessagesLoading] = useState(false);


  const API_BASE_URL =
  process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";

  const loadConversations = async () => {
    try {
      const data = await getConversations();
      // newest activity first
      setConversations(
        [...data].sort(
          (a, b) =>
            new Date(b.updated_at).getTime() - new Date(a.updated_at).getTime(),
        ),
      );
    } catch {
      // sidebar list is non-critical; ignore errors
    }
  };

  const selectConversation = async (id: string) => {
    if (chatLoading || id === activeConversationId) return;

    setActiveConversationId(id);
    setMessages([]);
    setChatError("");
    setMessagesLoading(true);

    try {
      const data = await getConversationMessages(id);
      setMessages(
        data.map((m) => ({
          id: m.id,
          role: m.role,
          content: m.content,
          sources: m.sources ?? undefined,
        })),
      );
      messageIdRef.current = data.reduce((max, m) => Math.max(max, m.id), 0);
    } catch {
      setChatError("Could not load this conversation");
    } finally {
      setMessagesLoading(false);
    }
  };

  const handleCreateConversation = async (title: string) => {
    const created = await createConversation(title); // throws -> modal shows error
    setConversations((previous) => [created, ...previous]);
    setActiveConversationId(created.id);
    setMessages([]);
    messageIdRef.current = 0;
    setQuestion("");
    setChatError("");
    setShowNewChatModal(false);
  };

  const sendMessage = async (question: string) => {
    try {
      if (!question.trim()) {
        throw new Error("Input field required");
      }

      const prompt = question.trim();
      const userMessageId = ++messageIdRef.current;
      const assistantMessageId = userMessageId + 1;
      messageIdRef.current = assistantMessageId;

      setMessages((previous) => [
        ...previous,
        { id: userMessageId, role: "user", content: prompt },
        { id: assistantMessageId, role: "assistant", content: "" },
      ]);
      setQuestion("");
      setChatLoading(true);
      setChatError("");

      // If no conversation is open (e.g. a suggestion was clicked), create one automatically
      let conversationId = activeConversationId;
      if (!conversationId) {
        const created = await createConversation(prompt.slice(0, 50));
        conversationId = created.id;
        setActiveConversationId(created.id);
        setConversations((previous) => [created, ...previous]);
      }

      const payload = {
        question: prompt,
        thread_id: conversationId, // conversation id is used as the thread id
      };

      const response = await fetch(`${API_BASE_URL}/chat/stream`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify(payload),
      });
      if (!response.ok) {
        throw new Error("Backend request failed");
      }
      const reader = response.body?.getReader();
      if (!reader) {
        throw new Error("Response stream is not available");
      }

      const decoder = new TextDecoder();
      let buffer = "";

      const processSseEvent = (rawEvent: string) => {
        const data = rawEvent
          .split("\n")
          .filter((line) => line.startsWith("data:"))
          .map((line) => line.slice(5).trimStart())
          .join("\n");

        if (!data) return;

        const event = JSON.parse(data) as
          | { type: "token"; text: string }
          | { type: "sources"; sources: Source[] };

        if (event.type === "token") {
          setMessages((previous) =>
            previous.map((message) =>
              message.id === assistantMessageId
                ? {
                    ...message,
                    content: message.content + event.text,
                  }
                : message,
            ),
          );
        }

        if (event.type === "sources") {
          setMessages((previous) =>
            previous.map((message) =>
              message.id === assistantMessageId
                ? { ...message, sources: event.sources }
                : message,
            ),
          );
        }
      };

      while (true) {
        const { done, value } = await reader.read();

        if (done) break;

        buffer += decoder.decode(value, { stream: true });
        buffer = buffer.replace(/\r\n/g, "\n");

        let eventEnd = buffer.indexOf("\n\n");

        while (eventEnd !== -1) {
          const rawEvent = buffer.slice(0, eventEnd);
          buffer = buffer.slice(eventEnd + 2);

          processSseEvent(rawEvent);

          eventEnd = buffer.indexOf("\n\n");
        }
      }

      // Flush any remaining bytes from the decoder.
      buffer += decoder.decode();
      buffer = buffer.replace(/\r\n/g, "\n");

      // Process any complete events still in the buffer.
      let eventEnd = buffer.indexOf("\n\n");

      while (eventEnd !== -1) {
        const rawEvent = buffer.slice(0, eventEnd);
        buffer = buffer.slice(eventEnd + 2);

        processSseEvent(rawEvent);

        eventEnd = buffer.indexOf("\n\n");
      }

      // Process a final event if the stream ended without a blank-line delimiter.
      if (buffer.trim()) {
        processSseEvent(buffer);
      }
      loadConversations();
    } catch {
      setChatError("Issue");
    } finally {
      setChatLoading(false);
    }
  };

  

  useEffect(() => {
    const checkBackend = async () => {
      try {
        const response = await fetch(`${API_BASE_URL}/health`);
        if (!response.ok) {
          throw new Error("Backend request failed");
        }

        const data = await response.json();
        setStatus(data.status);
      } catch {
        setError("Could not connect to backend");
      } finally {
        setHealthLoading(false);
      }
    };

    checkBackend();
  }, []);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, chatLoading]);

  useEffect(() => {
  loadConversations();
}, []);

  useEffect(() => {
    if (textareaRef.current) {
      textareaRef.current.style.height = "24px";
      textareaRef.current.style.height = `${Math.min(
        textareaRef.current.scrollHeight,
        160,
      )}px`;
    }
  }, [question]);

  const handleSubmit = (event: FormEvent) => {
    event.preventDefault();
    if (!chatLoading) {
      sendMessage(question);
    }
  };

  const handleKeyDown = (event: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if (event.key === "Enter" && !event.shiftKey) {
      event.preventDefault();
      if (!chatLoading) {
        sendMessage(question);
      }
    }
  };

  const startNewChat = () => {
  setShowNewChatModal(true);
};

  return (
    <div className="app-shell">
      <aside className="sidebar" aria-label="Chat sidebar">
        <div className="brand">
          <div className="brand-mark" aria-hidden="true">
            <svg viewBox="0 0 24 24" fill="none">
              <path
                d="M5 7.5h14M5 12h14M5 16.5h14"
                stroke="currentColor"
                strokeWidth="1.7"
                strokeLinecap="round"
              />
            </svg>
          </div>
          <span>RAG Assistant</span>
        </div>

        <button
          className="new-chat-button"
          type="button"
          onClick={startNewChat}
          disabled={chatLoading || !!error}
        >
          <svg viewBox="0 0 24 24" fill="none" aria-hidden="true">
            <path
              d="M12 5v14M5 12h14"
              stroke="currentColor"
              strokeWidth="1.8"
              strokeLinecap="round"
            />
          </svg>
          New conversation
        </button>

       <div className="sidebar-section">
  <p className="sidebar-label">Conversations</p>
  {conversations.length > 0 ? (
    <div className="conversation-list">
      {conversations.map((conversation) => (
        <button
          key={conversation.id}
          type="button"
          className={`conversation-item ${
            conversation.id === activeConversationId
              ? "conversation-item-active"
              : ""
          }`}
          onClick={() => selectConversation(conversation.id)}
          disabled={chatLoading}
          title={conversation.title}
        >
          <span className="chat-preview-dot" />
          <span className="chat-preview-text">{conversation.title}</span>
        </button>
      ))}
    </div>
  ) : (
    <p className="empty-history">No recent conversations</p>
  )}
</div>

        <div className="sidebar-footer">
          <span className={`status-dot ${error ? "status-dot-error" : ""}`} />
          <div>
            <span className="status-label">Backend</span>
            <span className="status-value">
              {healthLoading
                ? "Connecting"
                : error
                  ? "Offline"
                  : status || "Online"}
            </span>
          </div>
        </div>
      </aside>

      <main className="chat-panel">
        <header className="chat-header">
          <div>
            <p className="header-kicker">Knowledge workspace</p>
            <h1>RAG Knowledge Assistant</h1>
          </div>

          <div className="header-actions">
            <div
              className="header-status"
              title={error || `Backend status: ${status}`}
            >
              <span
                className={`status-dot ${error ? "status-dot-error" : ""}`}
              />
              {healthLoading ? "Connecting" : error ? "Offline" : "Online"}
            </div>

            <Link href="/documents" className="header-link">
              <svg viewBox="0 0 20 20" fill="none" aria-hidden="true">
                <path
                  d="M5.5 3.5h6l3 3v10h-9v-13Z"
                  stroke="currentColor"
                  strokeWidth="1.4"
                  strokeLinejoin="round"
                />
                <path
                  d="M11.5 3.5v3h3M7.5 10h5M7.5 13h5"
                  stroke="currentColor"
                  strokeWidth="1.4"
                  strokeLinecap="round"
                />
              </svg>
              Documents
            </Link>
          </div>
        </header>

        <section className="conversation" aria-live="polite">
          {messages.length === 0 && !messagesLoading ? (
            <div className="welcome">
              <div className="welcome-mark" aria-hidden="true">
                <svg viewBox="0 0 32 32" fill="none">
                  <path
                    d="M7 9.5h18M7 16h18M7 22.5h18"
                    stroke="currentColor"
                    strokeWidth="1.8"
                    strokeLinecap="round"
                  />
                  <circle
                    cx="7"
                    cy="9.5"
                    r="1.5"
                    fill="currentColor"
                    stroke="none"
                  />
                  <circle
                    cx="7"
                    cy="16"
                    r="1.5"
                    fill="currentColor"
                    stroke="none"
                  />
                  <circle
                    cx="7"
                    cy="22.5"
                    r="1.5"
                    fill="currentColor"
                    stroke="none"
                  />
                </svg>
              </div>
              <p className="welcome-kicker">RAG Assistant</p>
              <h2>What would you like to know?</h2>
              <p className="welcome-copy">
                Ask a question about the documents in your knowledge base.
              </p>

              <div className="suggestions">
                {[
                  "Summarize the key points",
                  "What topics are covered?",
                  "Find the most important details",
                ].map((suggestion) => (
                  <button
                    key={suggestion}
                    type="button"
                    onClick={() => sendMessage(suggestion)}
                    disabled={chatLoading || !!error}
                  >
                    {suggestion}
                    <svg viewBox="0 0 20 20" fill="none" aria-hidden="true">
                      <path
                        d="m7.5 5 5 5-5 5"
                        stroke="currentColor"
                        strokeWidth="1.5"
                        strokeLinecap="round"
                        strokeLinejoin="round"
                      />
                    </svg>
                  </button>
                ))}
              </div>
            </div>
          ) : (
            <div className="message-list">
              {messages.map((message) => (
                <article
                  key={message.id}
                  className={`message-row ${message.role === "user" ? "user-row" : "assistant-row"}`}
                >
                  {message.role === "assistant" && (
                    <div className="assistant-avatar" aria-hidden="true">
                      <svg viewBox="0 0 24 24" fill="none">
                        <path
                          d="M6 8h12M6 12h12M6 16h12"
                          stroke="currentColor"
                          strokeWidth="1.6"
                          strokeLinecap="round"
                        />
                      </svg>
                    </div>
                  )}
                  <div className="message-column">
                    <div className={`message-bubble ${message.role}`}>
                      {message.content ||
                        (chatLoading && message.role === "assistant" ? (
                          <span className="typing" aria-label="Thinking">
                            <i />
                            <i />
                            <i />
                          </span>
                        ) : null)}
                    </div>

                    {message.role === "assistant" &&
                      message.sources &&
                      message.sources.length > 0 && (
                        <div className="sources">
                          <p>Sources</p>
                          <div className="source-list">
                            {message.sources.map((source, index) => (
                              <div
                                className="source-item"
                                key={`${source.filename}-${index}`}
                              >
                                <svg
                                  viewBox="0 0 20 20"
                                  fill="none"
                                  aria-hidden="true"
                                >
                                  <path
                                    d="M5.5 3.5h6l3 3v10h-9v-13Z"
                                    stroke="currentColor"
                                    strokeWidth="1.25"
                                    strokeLinejoin="round"
                                  />
                                  <path
                                    d="M11.5 3.5v3h3M7.5 10h5M7.5 13h5"
                                    stroke="currentColor"
                                    strokeWidth="1.25"
                                    strokeLinecap="round"
                                  />
                                </svg>
                                <span>
                                  {source.filename || "Unknown document"}
                                  {source.page_number != null &&
                                    ` · Page ${source.page_number}`}
                                </span>
                              </div>
                            ))}
                          </div>
                        </div>
                      )}
                  </div>
                </article>
              ))}
              {chatError && <p className="chat-error">{chatError}</p>}
              <div ref={messagesEndRef} />
            </div>
          )}
        </section>

        <footer className="composer-area">
          {error && (
            <p className="connection-error">Could not connect to backend</p>
          )}
          <form className="composer" onSubmit={handleSubmit}>
            <textarea
              ref={textareaRef}
              value={question}
              onChange={(event) => setQuestion(event.target.value)}
              onKeyDown={handleKeyDown}
              placeholder="Ask a question..."
              rows={1}
              disabled={!!error}
            />
            <button
              className="send-button"
              type="submit"
              disabled={chatLoading || !question.trim() || !!error}
              aria-label="Send message"
            >
              {chatLoading ? (
                <span className="button-spinner" />
              ) : (
                <svg viewBox="0 0 24 24" fill="none" aria-hidden="true">
                  <path
                    d="m5 12 14-7-4.5 14-3-5-6.5-2Z"
                    stroke="currentColor"
                    strokeWidth="1.7"
                    strokeLinecap="round"
                    strokeLinejoin="round"
                  />
                  <path
                    d="M11.5 14 19 5"
                    stroke="currentColor"
                    strokeWidth="1.7"
                    strokeLinecap="round"
                  />
                </svg>
              )}
            </button>
          </form>
          <p className="composer-note">
            Answers may use retrieved documents and should be verified.
          </p>
        </footer>
      </main>
    
    <NewConversationModal
  open={showNewChatModal}
  onClose={() => setShowNewChatModal(false)}
  onCreate={handleCreateConversation}
/>
    
    
    </div>
  );
}
