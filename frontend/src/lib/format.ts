import type { Platform } from "./types";

export const PLATFORM_META: Record<Platform, { label: string; badgeClass: string }> = {
  reddit: { label: "Reddit", badgeClass: "bg-[#2E1C16] text-[#FB923C]" },
  x: { label: "X", badgeClass: "bg-[#1F2430] text-[#E2E8F0]" },
  huggingface: { label: "Hugging Face", badgeClass: "bg-[#2F2312] text-[#FBBF24]" },
  github: { label: "GitHub", badgeClass: "bg-[#1C2433] text-[#60A5FA]" },
  arxiv: { label: "arXiv", badgeClass: "bg-[#2B171A] text-[#F87171]" },
};

export const PLATFORM_ORDER: Platform[] = ["reddit", "x", "huggingface", "github", "arxiv"];

export function isPlatform(value: string | null): value is Platform {
  return PLATFORM_ORDER.includes(value as Platform);
}

export function timeAgo(iso: string | null | undefined): string {
  if (!iso) return "—";
  const seconds = Math.max(0, (Date.now() - new Date(iso).getTime()) / 1000);
  if (seconds < 60) return `${Math.floor(seconds)}s ago`;
  if (seconds < 3600) return `${Math.floor(seconds / 60)}m ago`;
  if (seconds < 86400) return `${Math.floor(seconds / 3600)}h ago`;
  return `${Math.floor(seconds / 86400)}d ago`;
}

export function fmtDateTime(iso: string | null | undefined): string {
  if (!iso) return "—";
  return new Date(iso).toISOString().replace("T", " ").slice(0, 16) + " UTC";
}

export function fmtNum(n: number): string {
  return n.toLocaleString("en-IN");
}

export function engagementLabel(platform: Platform): string {
  switch (platform) {
    case "github":
      return "stars";
    case "reddit":
      return "upvotes";
    case "x":
      return "likes+RTs";
    case "huggingface":
      return "upvotes/likes";
    default:
      return "citations";
  }
}
