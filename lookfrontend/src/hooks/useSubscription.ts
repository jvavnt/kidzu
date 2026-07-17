import { useMutation, useQuery } from '@tanstack/react-query'
import { apiClient } from '../lib/apiClient'
import type { Subscription } from '../types/api'

export function useSubscription() {
  return useQuery({
    queryKey: ['subscription', 'me'],
    queryFn: async () => (await apiClient.get<Subscription>('/subscriptions/me')).data,
  })
}

export function useCreateCheckout() {
  return useMutation({
    mutationFn: async () =>
      (await apiClient.post<{ checkout_url: string }>('/subscriptions/checkout')).data,
  })
}
