"use client";

import { useMemo, useRef, useState } from "react";
import { ChatMessageView } from "@/components/ChatMessageView";
import { streamChat, uploadImage } from "@/lib/api";
import { ChatMessage, Product } from "@/types/chat";

const EXAMPLES = [
  "I want a top and jeans for a USC game.",
  "Find me a smart-casual brunch outfit under $200.",
  "I need date-night shoes to go with my black dress."
];

export default function HomePage() {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [input, setInput] = useState("");
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [uploadState, setUploadState] = useState<"idle" | "uploading">("idle");
  const [isStreaming, setIsStreaming] = useState(false);
  const scrollRef = useRef<HTMLDivElement>(null);

  const canSend = useMemo(() => input.trim().length > 0 && !isStreaming, [input, isStreaming]);

  const scrollToBottom = () => {
    setTimeout(() => {
      scrollRef.current?.scrollTo({ top: scrollRef.current.scrollHeight, behavior: "smooth" });
    }, 10);
  };

  const onSubmit = async () => {
    if (!canSend) return;

    const userMessage: ChatMessage = { role: "user", content: input.trim() };
    const nextHistory = [...messages, userMessage];
    setMessages(nextHistory);
    setInput("");
    setIsStreaming(true);

    try {
      let imageUrl: string | undefined;
      if (selectedFile) {
        setUploadState("uploading");
        imageUrl = await uploadImage(selectedFile);
        setSelectedFile(null);
      }

      let assistantText = "";
      let assistantProducts: Product[] = [];
      setMessages((prev) => [...prev, { role: "assistant", content: "" }]);

      await streamChat({
        message: userMessage.content,
        history: nextHistory,
        imageUrl,
        onEvent: (event) => {
          if (event.type === "token" && event.token) {
            assistantText += event.token;
          }
          if (event.type === "products" && event.products) {
            assistantProducts = event.products;
          }
          if (event.type === "error") {
            assistantText += `\n\nError: ${event.message ?? "Unknown error"}`;
          }

          setMessages((prev) => {
            const copy = [...prev];
            copy[copy.length - 1] = {
              role: "assistant",
              content: assistantText,
              products: assistantProducts
            };
            return copy;
          });
          scrollToBottom();
        }
      });
    } catch (error) {
      setMessages((prev) => {
        const copy = [...prev];
        const errorMessage = {
          role: "assistant" as const,
          content: `Something went wrong: ${(error as Error).message}`
        };

        if (copy.length > 0 && copy[copy.length - 1]?.role === "assistant") {
          copy[copy.length - 1] = errorMessage;
        } else {
          copy.push(errorMessage);
        }

        return copy;
      });
    } finally {
      setUploadState("idle");
      setIsStreaming(false);
      scrollToBottom();
    }
  };

  return (
    <main className="app-shell">
      <header className="header">
        <h1>StylAI</h1>
        <p>Your conversational personal stylist</p>
      </header>

      <section className="chat-history">
        <div className="messages" ref={scrollRef}>
          {messages.length === 0 ? (
            <div className="message">
              Tell me what you need, and I will curate a cohesive look with direct shopping options.
            </div>
          ) : (
            messages.map((message, index) => <ChatMessageView key={index} message={message} />)
          )}
        </div>
      </section>

      <section className="composer">
        <div className="examples">
          {EXAMPLES.map((example) => (
            <button
              key={example}
              type="button"
              className="example-pill"
              onClick={() => setInput(example)}
              disabled={isStreaming}
            >
              {example}
            </button>
          ))}
        </div>

        <textarea
          value={input}
          onChange={(event) => setInput(event.target.value)}
          placeholder="Describe the outfit you want, or attach an image and ask for complementary pieces..."
        />

        <div className="row">
          <input
            type="file"
            accept="image/*"
            onChange={(event) => setSelectedFile(event.target.files?.[0] ?? null)}
            disabled={isStreaming || uploadState === "uploading"}
          />
          <button onClick={onSubmit} disabled={!canSend || uploadState === "uploading"}>
            {uploadState === "uploading" ? "Uploading image..." : isStreaming ? "Styling..." : "Send"}
          </button>
        </div>
      </section>
    </main>
  );
}
