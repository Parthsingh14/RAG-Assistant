import Link from "next/link";
import DocumentManager from "@/components/DocumentManager";

export default function DocumentsPage() {
  return (
    <div className="docs-page">
      <div className="docs-container">
        <header className="docs-header">
          <div>
            <p className="header-kicker">Knowledge workspace</p>
            <h1>Document Management</h1>
          </div>

          <Link href="/" className="header-link">
            <svg viewBox="0 0 20 20" fill="none" aria-hidden="true">
              <path
                d="M12.5 5 7.5 10l5 5"
                stroke="currentColor"
                strokeWidth="1.6"
                strokeLinecap="round"
                strokeLinejoin="round"
              />
            </svg>
            Back to chat
          </Link>
        </header>

        <DocumentManager />
      </div>
    </div>
  );
}