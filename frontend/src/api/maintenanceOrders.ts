import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { api, toQuery } from './client'
import type { MaintenanceOrder } from './types'

export function useMaintenanceOrders(filters: { status?: string } = {}) {
  return useQuery({
    queryKey: ['maintenance-orders', filters],
    queryFn: () => api.get<MaintenanceOrder[]>(`/maintenance-orders${toQuery(filters)}`),
  })
}

export function useCreateMaintenanceOrder() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (data: Partial<MaintenanceOrder>) => api.post<MaintenanceOrder>('/maintenance-orders', data),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['maintenance-orders'] }),
  })
}

export function useUpdateMaintenanceOrder() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: ({ id, data }: { id: number; data: Partial<MaintenanceOrder> }) =>
      api.put<MaintenanceOrder>(`/maintenance-orders/${id}`, data),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['maintenance-orders'] }),
  })
}

export function useDeleteMaintenanceOrder() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (id: number) => api.delete<void>(`/maintenance-orders/${id}`),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['maintenance-orders'] }),
  })
}

export function useAddMaintenanceOrderMaterial() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: ({ id, material_id, quantity_used }: { id: number; material_id: number; quantity_used: number }) =>
      api.post<MaintenanceOrder>(`/maintenance-orders/${id}/materials`, { material_id, quantity_used }),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['maintenance-orders'] }),
  })
}

export function useRemoveMaintenanceOrderMaterial() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: ({ id, materialId }: { id: number; materialId: number }) =>
      api.delete<MaintenanceOrder>(`/maintenance-orders/${id}/materials/${materialId}`),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['maintenance-orders'] }),
  })
}
