import { ChatMessage, StreamEvent } from "@/types/chat";

const BACKEND_URL = process.env.NEXT_PUBLIC_BACKEND_URL ?? "http://localhost:8000";

export async function uploadImage(file: File): Promise<string> {
  const formData = new FormData();
  formData.append("file", file);

  const response = await fetch(`${BACKEND_URL}/api/upload`, {
    method: "POST",
    body: formData
  });

  if (!response.ok) {
    throw new Error("Image upload failed");
  }

  const data = (await response.json()) as { image_url: string };
  return data.image_url;
}

export async function streamChat(args: {
  message: string;
  history: ChatMessage[];
  imageUrl?: string;
  onEvent: (event: StreamEvent) => void;
}): Promise<void> {
  const response = await fetch(`${BACKEND_URL}/api/chat/stream`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      message: args.message,
      history: args.history,
      image_url: args.imageUrl
    })
  });

  if (!response.ok || !response.body) {
    throw new Error("Failed to start chat stream");
  }

  const reader = response.body.getReader();
  const decoder = new TextDecoder("utf-8");
  let buffer = "";

  while (true) {
    const { done, value } = await reader.read();
    if (done) break;

    buffer += decoder.decode(value, { stream: true }).replace(/\r\n/g, "\n");
    const chunks = buffer.split("\n\n");
    buffer = chunks.pop() ?? "";

    for (const chunk of chunks) {
      const lines = chunk.split("\n");
      let eventType = "message";
      let eventData = "";

      for (const line of lines) {
        if (line.startsWith("event:")) {
          eventType = line.replace("event:", "").trim();
        }
        if (line.startsWith("data:")) {
          eventData += line.replace("data:", "").trim();
        }
      }

      if (!eventData) continue;
      const parsed = JSON.parse(eventData) as StreamEvent;
      const normalized = { ...parsed, type: eventType as StreamEvent["type"] };
      args.onEvent(normalized);
      if (normalized.type === "done") {
        return;
      }
    }
  }
}
