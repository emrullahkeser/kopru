import { clsx, type ClassValue } from "clsx";
import { twMerge } from "tailwind-merge";

export function cn(...siniflar: ClassValue[]) {
  return twMerge(clsx(siniflar));
}
