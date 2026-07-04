import { useMemo, useState } from 'react'
import { TableToolbarSearch, Dropdown, TextInput, Select, SelectItem, NumberInput, Tag } from '@carbon/react'
import DataTablePage from '../components/DataTablePage'
import EntityModal from '../components/EntityModal'
import RelationManager from '../components/RelationManager'
import StatusTag from '../components/StatusTag'
import {
  usePurchaseOrders,
  useCreatePurchaseOrder,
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
import { useUsers } from '../api/users'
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
const NEW_ORDER: Partial<PurchaseOrder> = {
  order_type: 'Material',
  status: 'Pending',
  request_date: new Date().toISOString().slice(0, 10),
  total_cost: 0,
}

function isMaterialLine(item: PurchaseOrderMaterialLine | PurchaseOrderServiceLine): item is PurchaseOrderMaterialLine {
  return 'material_id' in item
}

export default function PurchaseOrdersPage() {
  const [search, setSearch] = useState('')
  const [statusFilter, setStatusFilter] = useState<string | null>(null)
  const [selected, setSelected] = useState<PurchaseOrder | null>(null)
  const [isCreating, setIsCreating] = useState(false)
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
  const { data: users } = useUsers()
  const createMutation = useCreatePurchaseOrder()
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
  function openCreateModal() {
    setIsCreating(true)
    setForm(NEW_ORDER)
  }
  function closeModal() {
    setSelected(null)
    setIsCreating(false)
    setForm({})
  }
  function handleSave() {
    if (isCreating) {
      createMutation.mutate(form, { onSuccess: closeModal })
    } else if (selected) {
      updateMutation.mutate(
        {
          id: selected.purchase_order_id,
          data: { status: form.status, location_id: form.location_id, total_cost: form.total_cost, fulfillment_date: form.fulfillment_date ?? null },
        },
        { onSuccess: closeModal },
      )
    }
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

  const isModalOpen = !!selected || isCreating
  const orderType = isCreating ? form.order_type : selected?.order_type
  const canSave = !!form.requestor_id && !!form.location_id && !!form.order_type && form.total_cost !== undefined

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
        onAddNew={openCreateModal}
        addNewLabel="Add purchase order"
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

      {isModalOpen && (
        <EntityModal
          open={isModalOpen}
          onClose={closeModal}
          title={isCreating ? 'New Purchase Order' : `Purchase Order #${(selected as PurchaseOrder).purchase_order_id}`}
          label={orderType}
          onSave={handleSave}
          saveLoading={createMutation.isPending || updateMutation.isPending}
          saveDisabled={isCreating && !canSave}
          onDelete={isCreating ? undefined : handleDelete}
          deleteLoading={deleteMutation.isPending}
          errorMessage={(createMutation.error as Error)?.message ?? (updateMutation.error as Error)?.message ?? null}
        >
          {isCreating ? (
            <>
              <Select id="po-type-new" labelText="Order type" value={form.order_type ?? ''} onChange={(e) => setForm({ ...form, order_type: e.target.value as 'Material' | 'Service' })}>
                <SelectItem value="Material" text="Material" />
                <SelectItem value="Service" text="Service" />
              </Select>
              <Select
                id="po-requestor-new"
                labelText="Requestor"
                value={form.requestor_id ?? ''}
                onChange={(e) => setForm({ ...form, requestor_id: Number(e.target.value) })}
              >
                <SelectItem value="" text="— Select requestor —" />
                {users?.map((u) => (
                  <SelectItem key={u.user_id} value={u.user_id} text={u.name} />
                ))}
              </Select>
              <TextInput
                id="po-request-date-new"
                labelText="Request date"
                type="date"
                value={form.request_date ?? ''}
                onChange={(e) => setForm({ ...form, request_date: e.target.value })}
              />
            </>
          ) : (
            <>
              <TextInput id="po-type" labelText="Order type" value={selected?.order_type ?? ''} readOnly />
              <TextInput id="po-requestor" labelText="Requestor" value={selected?.requestor_name ?? '—'} readOnly />
              <TextInput id="po-request-date" labelText="Request date" value={selected?.request_date ?? ''} readOnly />
            </>
          )}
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
            <SelectItem value="" text="— Select location —" />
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

          {!isCreating && orderType === 'Material' && (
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
                  <div style={{ width: '100px' }}>
                    <NumberInput id="po-add-qty" label="Qty" min={0.01} step={0.01} value={addQty} onChange={(_e, { value }) => setAddQty(Number(value))} />
                  </div>
                  <div style={{ width: '110px' }}>
                    <NumberInput
                      id="po-add-unit-cost"
                      label="$/unit"
                      min={0}
                      step={0.01}
                      value={addUnitCost}
                      onChange={(_e, { value }) => setAddUnitCost(Number(value))}
                    />
                  </div>
                </>
              }
              onAdd={handleAddMaterial}
              addLoading={addMaterialMutation.isPending}
            />
          )}
          {!isCreating && orderType === 'Service' && (
            <RelationManager
              title="Services"
              items={serviceItems.map((s) => ({ id: s.service_id, label: `${s.service_name} ($${s.cost})` }))}
              onRemove={handleRemoveService}
              removeLoading={removeServiceMutation.isPending}
              options={availableServices}
              selectedOptionId={addServiceId}
              onSelectOption={setAddServiceId}
              extraFields={
                <div style={{ width: '110px' }}>
                  <NumberInput id="po-add-cost" label="Cost" min={0} step={0.01} value={addCost} onChange={(_e, { value }) => setAddCost(Number(value))} />
                </div>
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
