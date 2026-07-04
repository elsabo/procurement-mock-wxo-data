import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { api, toQuery } from './client'
import type { InventoryItem } from './types'

export function useInventory(filters: { location_id?: number; material_id?: number } = {}) {
  return useQuery({
    queryKey: ['inventory', filters],
    queryFn: () => api.get<InventoryItem[]>(`/inventory${toQuery(filters)}`),
  })
}

export function useCreateInventoryItem() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (data: Partial<InventoryItem>) => api.post<InventoryItem>('/inventory', data),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['inventory'] }),
  })
}

export function useUpdateInventoryItem() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: ({ id, data }: { id: number; data: Partial<InventoryItem> }) => api.put<InventoryItem>(`/inventory/${id}`, data),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['inventory'] }),
  })
}

export function useDeleteInventoryItem() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (id: number) => api.delete<void>(`/inventory/${id}`),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['inventory'] }),
  })
}
