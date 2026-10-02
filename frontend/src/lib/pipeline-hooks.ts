import { useEffect, useRef } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { toast } from "sonner";

import { apiGet, apiPost } from "./api";
import type {
  AcceleratingResponse,
  Cadence,
  PipelineStatus,
  SubscribeResponse,
  TrendHistory,
  TrendListResponse,
} from "./types";

/** Live pipeline status. Polls faster while a run is in flight, and
 * invalidates trend/feed queries the moment a run completes. */
export function usePipelineStatus() {
  const queryClient = useQueryClient();
  const wasRunning = useRef(false);

  const query = useQuery({
    queryKey: ["status"],
    queryFn: () => apiGet<PipelineStatus>("/status"),
    refetchInterval: (query) => (query.state.data?.running ? 4000 : 20000),
  });

  useEffect(() => {
    if (query.data?.running) {
      wasRunning.current = true;
    } else if (wasRunning.current) {
      wasRunning.current = false;
      void queryClient.invalidateQueries({ queryKey: ["trends"] });
      void queryClient.invalidateQueries({ queryKey: ["feed"] });
    }
  }, [query.data?.running, queryClient]);

  return query;
}

export function useTrends(source: string | null) {
  const params = new URLSearchParams({ limit: "24" });
  if (source) params.set("source", source);
  return useQuery({
    queryKey: ["trends", source],
    queryFn: () => apiGet<TrendListResponse>(`/trends?${params.toString()}`),
    refetchInterval: 60000,
  });
}

export function useFeed(source: string | null) {
  const params = new URLSearchParams({ limit: "30" });
  if (source) params.set("source", source);
  return useQuery({
    queryKey: ["feed", source],
    queryFn: () => apiGet<TrendListResponse>(`/feed?${params.toString()}`),
    refetchInterval: 60000,
  });
}

export function useTrendHistory(trendId: string | undefined) {
  return useQuery({
    queryKey: ["history", trendId],
    queryFn: () => apiGet<TrendHistory>(`/trends/${trendId}/history`),
    enabled: Boolean(trendId),
  });
}

export function useAccelerating() {
  return useQuery({
    queryKey: ["accelerating"],
    queryFn: () => apiGet<AcceleratingResponse>("/accelerating?limit=5"),
    refetchInterval: 60000,
  });
}

export function useSubscribe() {
  return useMutation({
    mutationFn: (payload: { email: string; cadence: Cadence }) =>
      apiPost<SubscribeResponse>("/subscribe", payload),
    onSuccess: (data) => toast.success(data.message),
    onError: (error) => toast.error(`Could not subscribe: ${error.message}`),
  });
}
