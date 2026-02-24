import { Product } from "@/types/chat";

export function ProductCard({ product }: { product: Product }) {
  return (
    <article className="product-card">
      <img src={product.image_url} alt={product.name} />
      <h4>{product.name}</h4>
      <p className="meta">{product.price}</p>
      <p className="stylist-note">{product.stylist_note}</p>
      <p>
        <a href={product.merchant_url} target="_blank" rel="noreferrer">
          View at {product.merchant_name ?? "merchant"}
        </a>
      </p>
    </article>
  );
}
