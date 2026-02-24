import { ChatMessage } from "@/types/chat";
import { ProductCard } from "./ProductCard";

export function ChatMessageView({ message }: { message: ChatMessage }) {
  return (
    <div className={`message ${message.role}`}>
      <div>{message.content}</div>
      {message.products && message.products.length > 0 ? (
        <div className="products" style={{ marginTop: 10 }}>
          {message.products.map((product) => (
            <ProductCard key={product.id} product={product} />
          ))}
        </div>
      ) : null}
    </div>
  );
}
