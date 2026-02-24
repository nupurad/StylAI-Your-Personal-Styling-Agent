export type Role = "user" | "assistant";

export interface Product {
  id: string;
  name: string;
  price: string;
  image_url: string;
  merchant_url: string;
  merchant_name?: string;
  stylist_note: string;
}

export interface ChatMessage {
  role: Role;
  content: string;
  products?: Product[];
}

export interface StreamEvent {
  type: "token" | "products" | "done" | "error";
  token?: string;
  products?: Product[];
  message?: string;
}
