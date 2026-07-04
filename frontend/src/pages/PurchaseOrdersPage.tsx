import { useMemo, useState } from 'react'
import { TableToolbarSearch, Dropdown, TextInput, Select, SelectItem, NumberInput, Tag } from '@carbon/react'
import DataTablePage from '../components/DataTablePage'
import EntityModal from '../components/EntityModal'
import RelationManager from '../components/RelationManager'
import StatusTag from '../components/StatusTag'
import {
  usePurchaseOrders,
  useUpdatePurchaseOrder,
  useDeletePurchaseOrder,
  useAddPurchaseOrderMaterial,
  useRemovePurchaseOrderMaterial,
  useAddPurchaseOrderService,
  useRemovePurchaseOrderService,
} from '../api/purchaseOrders'
import { useLocations } from '../api/locations'
import { useMaterials } from '../api/materials'
import { useServices } from '../api/services'
import type { PurchaseOrder, PurchaseOrderMaterialLine, PurchaseOrderServiceLine } from '../api/types'

const HEADERS = [
  { key: 'type', header: 'Type' },
  { key: 'requestor', header: 'Requestor' },
  { key: 'location', header: 'Location' },
  { key: 'cost', header: 'Total Cost' },
  { key: 'status', header: 'Status' },
  { key: 'dates', header: 'Request / Fulfillment' },
]

const STATUSES = ['Pending', 'Approved', 'Fulfilled', 'Cancelled']
const STATUS_COLORS = { Fulfilled: 'green', Approved: 'blue', Pending: 'purple' } as const

function isMaterialLine(item: PurchaseOrderMaterialLine | PurchaseOrderServiceLine): item is PurchaseOrderMaterialLine {
  return 'material_id' in item
}

export default function PurchaseOrdersPage() {
  const [search, setSearch] = useState('')
  const [statusFilter, setStatusFilter] = useState<string | null>(null)
  const [selected, setSelected] = useState<PurchaseOrder | null>(null)
  const [form, setForm] = useState<Partial<PurchaseOrder>>({})
  const [addMaterialId, setAddMaterialId] = useState<number | null>(null)
  const [addQty, setAddQty] = useState(1)
  const [addUnitCost, setAddUnitCost] = useState(0)
  const [addServiceId, setAddServiceId] = useState<number | null>(null)
  const [addCost, setAddCost] = useState(0)

  const { data, isLoading, error } = usePurchaseOrders(statusFilter ? { status: statusFilter } : {})
  const { data: locations } = useLocations()
  const { data: materials } = useMaterials()
  const { data: services } = useServices()
  const updateMutation = useUpdatePurchaseOrder()
  const deleteMutation = useDeletePurchaseOrder()
  const addMaterialMutation = useAddPurchaseOrderMaterial()
  const removeMaterialMutation = useRemovePurchaseOrderMaterial()
  const addServiceMutation = useAddPurchaseOrderService()
  const removeServiceMutation = useRemovePurchaseOrderService()

  const filtered = useMemo(() => {
    if (!data) return []
    const q = search.trim().toLowerCase()
    if (!q) return data
    return data.filter((o) => o.order_type.toLowerCase().includes(q))
  }, [data, search])

  function openModal(o: PurchaseOrder) {
    setSelected(o)
    setForm(o)
    setAddMaterialId(null)
    setAddServiceId(null)
  }
  function closeModal() {
    setSelected(null)
    setForm({})
  }
  function handleSave() {
    if (!selected) return
    updateMutation.mutate(
      {
        id: selected.purchase_order_id,
        data: { status: form.status, location_id: form.location_id, total_cost: form.total_cost, fulfillment_date: form.fulfillment_date ?? null },
      },
      { onSuccess: closeModal },
    )
  }
  function handleDelete() {
    if (!selected) return
    if (!confirm(`Delete purchase order #${selected.purchase_order_id}?`)) return
    deleteMutation.mutate(selected.purchase_order_id, { onSuccess: closeModal })
  }
  function handleAddMaterial() {
    if (!selected || !addMaterialId) return
    addMaterialMutation.mutate(
      { id: selected.purchase_order_id, material_id: addMaterialId, quantity: addQty, unit_cost: addUnitCost },
      { onSuccess: (updated) => { setForm(updated); setAddMaterialId(null); setAddQty(1); setAddUnitCost(0) } },
    )
  }
  function handleRemoveMaterial(materialId: number) {
    if (!selected) return
    removeMaterialMutation.mutate({ id: selected.purchase_order_id, materialId }, { onSuccess: (updated) => setForm(updated) })
  }
  function handleAddService() {
    if (!selected || !addServiceId) return
    addServiceMutation.mutate(
      { id: selected.purchase_order_id, service_id: addServiceId, cost: addCost },
      { onSuccess: (updated) => { setForm(updated); setAddServiceId(null); setAddCost(0) } },
    )
  }
  function handleRemoveService(serviceId: number) {
    if (!selected) return
    removeServiceMutation.mutate({ id: selected.purchase_order_id, serviceId }, { onSuccess: (updated) => setForm(updated) })
  }

  const items = form.items ?? []
  const materialItems = items.filter(isMaterialLine)
  const serviceItems = items.filter((i): i is PurchaseOrderServiceLine => !isMaterialLine(i))
  const availableMaterials = (materials ?? [])
    .filter((m) => !materialItems.some((mi) => mi.material_id === m.material_id))
    .map((m) => ({ id: m.material_id, label: `${m.internal_code} — ${m.short_description}` }))
  const availableServices = (services ?? [])
    .filter((s) => !serviceItems.some((si) => si.service_id === s.service_id))
    .map((s) => ({ id: s.service_id, label: s.short_description }))

  return (
    <>
      <DataTablePage
        title="Purchase Orders"
        headers={HEADERS}
        items={filtered}
        getId={(o) => o.purchase_order_id}
        isLoading={isLoading}
        error={error ? (error as Error).message : undefined}
        onRowClick={openModal}
        renderRow={(o) => ({
          type: <Tag type="cool-gray">{o.order_type}</Tag>,
          requestor: o.requestor_name ?? '—',
          location: o.location_name ?? '—',
          cost: `$${Number(o.total_cost).toFixed(2)}`,
          status: <StatusTag status={o.status} colorMap={STATUS_COLORS} />,
          dates: `${o.request_date} → ${o.fulfillment_date ?? '—'}`,
        })}
        toolbar={
          <>
            <TableToolbarSearch persistent placeholder="Search by type…" onChange={(_e, value) => setSearch(value ?? '')} />
            <Dropdown
              id="po-status-filter"
              titleText=""
              label="All statuses"
              items={[null, ...STATUSES]}
              itemToString={(item) => item ?? 'All statuses'}
              selectedItem={statusFilter}
              onChange={(e: { selectedItem: string | null }) => setStatusFilter(e.selectedItem)}
            />
          </>
        }
      />

      {selected && (
        <EntityModal
          open={!!selected}
          onClose={closeModal}
          title={`Purchase Order #${selected.purchase_order_id}`}
          label={selected.order_type}
          onSave={handleSave}
          saveLoading={updateMutation.isPending}
          onDelete={handleDelete}
          deleteLoading={deleteMutation.isPending}
          errorMessage={updateMutation.error ? (updateMutation.error as Error).message : null}
        >
          <TextInput id="po-type" labelText="Order type" value={selected.order_type} readOnly />
          <TextInput id="po-requestor" labelText="Requestor" value={selected.requestor_name ?? '—'} readOnly />
          <TextInput id="po-request-date" labelText="Request date" value={selected.request_date} readOnly />
          <Select id="po-status" labelText="Status" value={form.status ?? ''} onChange={(e) => setForm({ ...form, status: e.target.value })}>
            {STATUSES.map((s) => (
              <SelectItem key={s} value={s} text={s} />
            ))}
          </Select>
          <Select
            id="po-location"
            labelText="Location"
            value={form.location_id ?? ''}
            onChange={(e) => setForm({ ...form, location_id: Number(e.target.value) })}
          >
            {locations?.map((l) => (
              <SelectItem key={l.location_id} value={l.location_id} text={l.name} />
            ))}
          </Select>
          <NumberInput
            id="po-total-cost"
            label="Total cost"
            value={Number(form.total_cost ?? 0)}
            onChange={(_e, { value }) => setForm({ ...form, total_cost: Number(value) })}
          />
          <TextInput
            id="po-fulfillment"
            labelText="Fulfillment date"
            type="date"
            value={form.fulfillment_date ?? ''}
            onChange={(e) => setForm({ ...form, fulfillment_date: e.target.value })}
          />

          {selected.order_type === 'Material' ? (
            <RelationManager
              title="Materials"
              items={materialItems.map((m) => ({
                id: m.material_id,
                label: `${m.material_code} — ${m.material_name} (qty: ${m.quantity}, $${m.unit_cost}/unit)`,
              }))}
              onRemove={handleRemoveMaterial}
              removeLoading={removeMaterialMutation.isPending}
              options={availableMaterials}
              selectedOptionId={addMaterialId}
              onSelectOption={setAddMaterialId}
              extraFields={
                <>
                  <NumberInput id="po-add-qty" label="Qty" min={0.01} step={0.01} value={addQty} onChange={(_e, { value }) => setAddQty(Number(value))} />
                  <NumberInput
                    id="po-add-unit-cost"
                    label="$/unit"
                    min={0}
                    step={0.01}
                    value={addUnitCost}
                    onChange={(_e, { value }) => setAddUnitCost(Number(value))}
                  />
                </>
              }
              onAdd={handleAddMaterial}
              addLoading={addMaterialMutation.isPending}
            />
          ) : (
            <RelationManager
              title="Services"
              items={serviceItems.map((s) => ({ id: s.service_id, label: `${s.service_name} ($${s.cost})` }))}
              onRemove={handleRemoveService}
              removeLoading={removeServiceMutation.isPending}
              options={availableServices}
              selectedOptionId={addServiceId}
              onSelectOption={setAddServiceId}
              extraFields={
                <NumberInput id="po-add-cost" label="Cost" min={0} step={0.01} value={addCost} onChange={(_e, { value }) => setAddCost(Number(value))} />
              }
              onAdd={handleAddService}
              addLoading={addServiceMutation.isPending}
            />
          )}
        </EntityModal>
      )}
    </>
  )
}
