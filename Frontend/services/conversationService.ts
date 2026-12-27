const API_BASE_URL =
  process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";

const BASE_URL = `${API_BASE_URL}/conversation`;

export type Conversation = {
  id: string;
  title: string;
  created_at: string;
  updated_at: string;
};

export type ConversationMessage = {
  id: number;
  conversation_id: string;
  role: "user" | "assistant";
  content: string;
  sources: { filename: string | null; page_number: number | null }[] | null;
  created_at: string;
};

export async function createConversation(title: string): Promise<Conversation> {
  const response = await fetch(`${BASE_URL}/`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ title }),
  });
  if (!response.ok) throw new Error("Failed to create conversation");
  return response.json();
}

export async function getConversations(): Promise<Conversation[]> {
  const response = await fetch(`${BASE_URL}/`);
  if (!response.ok) throw new Error("Failed to load conversations");
  return response.json();
}

export async function getConversationMessages(
  conversationId: string,
): Promise<ConversationMessage[]> {
  const response = await fetch(`${BASE_URL}/${conversationId}/messages`);
  if (!response.ok) throw new Error("Failed to load messages");
  return response.json();
}