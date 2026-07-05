import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { api, toQuery } from './client'
import type { Voucher } from './types'

export function useVouchers(filters: { status?: string } = {}) {
  return useQuery({
    queryKey: ['vouchers', filters],
    queryFn: () => api.get<Voucher[]>(`/vouchers${toQuery(filters)}`),
  })
}

export function useCreateVoucher() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (data: { inventory_id: number; user_id: number; qr_code: string; issue_date: string; expiry_date: string }) =>
      api.post<Voucher>('/vouchers', data),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['vouchers'] }),
  })
}

export function useUpdateVoucher() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: ({ id, data }: { id: number; data: { status?: string; expiry_date?: string } }) =>
      api.put<Voucher>(`/vouchers/${id}`, data),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['vouchers'] }),
  })
}

export function useDeleteVoucher() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (id: number) => api.delete<void>(`/vouchers/${id}`),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['vouchers'] }),
  })
}
