import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { api, toQuery } from './client'
import type { PurchaseOrder } from './types'

export function usePurchaseOrders(filters: { status?: string; order_type?: string } = {}) {
  return useQuery({
    queryKey: ['purchase-orders', filters],
    queryFn: () => api.get<PurchaseOrder[]>(`/purchase-orders${toQuery(filters)}`),
  })
}

export function useCreatePurchaseOrder() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (data: Partial<PurchaseOrder>) => api.post<PurchaseOrder>('/purchase-orders', data),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['purchase-orders'] }),
  })
}

export function useUpdatePurchaseOrder() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: ({ id, data }: { id: number; data: Partial<PurchaseOrder> }) => api.put<PurchaseOrder>(`/purchase-orders/${id}`, data),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['purchase-orders'] }),
  })
}

export function useDeletePurchaseOrder() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (id: number) => api.delete<void>(`/purchase-orders/${id}`),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['purchase-orders'] }),
  })
}

export function useAddPurchaseOrderMaterial() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: ({ id, material_id, quantity, unit_cost }: { id: number; material_id: number; quantity: number; unit_cost: number }) =>
      api.post<PurchaseOrder>(`/purchase-orders/${id}/materials`, { material_id, quantity, unit_cost }),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['purchase-orders'] }),
  })
}

export function useRemovePurchaseOrderMaterial() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: ({ id, materialId }: { id: number; materialId: number }) =>
      api.delete<PurchaseOrder>(`/purchase-orders/${id}/materials/${materialId}`),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['purchase-orders'] }),
  })
}

export function useAddPurchaseOrderService() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: ({ id, service_id, cost }: { id: number; service_id: number; cost: number }) =>
      api.post<PurchaseOrder>(`/purchase-orders/${id}/services`, { service_id, cost }),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['purchase-orders'] }),
  })
}

export function useRemovePurchaseOrderService() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: ({ id, serviceId }: { id: number; serviceId: number }) =>
      api.delete<PurchaseOrder>(`/purchase-orders/${id}/services/${serviceId}`),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['purchase-orders'] }),
  })
}
