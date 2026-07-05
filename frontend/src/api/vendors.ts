import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { api, toQuery } from './client'
import type { Vendor } from './types'

export function useVendors(filters: { location_id?: number } = {}) {
  return useQuery({
    queryKey: ['vendors', filters],
    queryFn: () => api.get<Vendor[]>(`/vendors${toQuery(filters)}`),
  })
}

export function useCreateVendor() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (data: Partial<Vendor>) => api.post<Vendor>('/vendors', data),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['vendors'] }),
  })
}

export function useUpdateVendor() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: ({ id, data }: { id: number; data: Partial<Vendor> | { location_ids: number[] } }) =>
      api.put<Vendor>(`/vendors/${id}`, data),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['vendors'] }),
  })
}

export function useDeleteVendor() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (id: number) => api.delete<void>(`/vendors/${id}`),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['vendors'] }),
  })
}
