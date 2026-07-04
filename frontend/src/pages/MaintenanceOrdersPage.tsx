import { useMemo, useState } from 'react'
import { TableToolbarSearch, Dropdown, TextInput, Select, SelectItem, NumberInput } from '@carbon/react'
import DataTablePage from '../components/DataTablePage'
import EntityModal from '../components/EntityModal'
import RelationManager from '../components/RelationManager'
import StatusTag from '../components/StatusTag'
import {
  useMaintenanceOrders,
  useUpdateMaintenanceOrder,
  useDeleteMaintenanceOrder,
  useAddMaintenanceOrderMaterial,
  useRemoveMaintenanceOrderMaterial,
} from '../api/maintenanceOrders'
import { useLocations } from '../api/locations'
import { useUsers } from '../api/users'
import { useMaterials } from '../api/materials'
import type { MaintenanceOrder } from '../api/types'

const HEADERS = [
  { key: 'name', header: 'Order' },
  { key: 'equipment', header: 'Equipment' },
  { key: 'location', header: 'Location' },
  { key: 'assigned', header: 'Assigned To' },
  { key: 'status', header: 'Status' },
  { key: 'dates', header: 'Request / Execution' },
]

const STATUSES = ['Pending', 'In Progress', 'Completed', 'Cancelled']
const STATUS_COLORS = { Completed: 'green', 'In Progress': 'blue', Pending: 'purple' } as const

export default function MaintenanceOrdersPage() {
  const [search, setSearch] = useState('')
  const [statusFilter, setStatusFilter] = useState<string | null>(null)
  const [selected, setSelected] = useState<MaintenanceOrder | null>(null)
  const [form, setForm] = useState<Partial<MaintenanceOrder>>({})
  const [addMaterialId, setAddMaterialId] = useState<number | null>(null)
  const [addQty, setAddQty] = useState(1)

  const { data, isLoading, error } = useMaintenanceOrders(statusFilter ? { status: statusFilter } : {})
  const { data: locations } = useLocations()
  const { data: users } = useUsers()
  const { data: materials } = useMaterials()
  const updateMutation = useUpdateMaintenanceOrder()
  const deleteMutation = useDeleteMaintenanceOrder()
  const addMaterialMutation = useAddMaintenanceOrderMaterial()
  const removeMaterialMutation = useRemoveMaintenanceOrderMaterial()

  const filtered = useMemo(() => {
    if (!data) return []
    const q = search.trim().toLowerCase()
    if (!q) return data
    return data.filter((o) => o.order_name.toLowerCase().includes(q) || o.short_description.toLowerCase().includes(q))
  }, [data, search])

  function openModal(o: MaintenanceOrder) {
    setSelected(o)
    setForm(o)
    setAddMaterialId(null)
    setAddQty(1)
  }
  function closeModal() {
    setSelected(null)
    setForm({})
  }
  function handleSave() {
    if (!selected) return
    updateMutation.mutate(
      {
        id: selected.maintenance_order_id,
        data: {
          order_name: form.order_name,
          equipment_name: form.equipment_name,
          short_description: form.short_description,
          long_description: form.long_description,
          status: form.status,
          location_id: form.location_id,
          assigned_to_id: form.assigned_to_id ?? null,
          execution_date: form.execution_date ?? null,
        },
      },
      { onSuccess: closeModal },
    )
  }
  function handleDelete() {
    if (!selected) return
    if (!confirm(`Delete maintenance order "${selected.order_name}"?`)) return
    deleteMutation.mutate(selected.maintenance_order_id, { onSuccess: closeModal })
  }
  function handleAddMaterial() {
    if (!selected || !addMaterialId) return
    addMaterialMutation.mutate(
      { id: selected.maintenance_order_id, material_id: addMaterialId, quantity_used: addQty },
      {
        onSuccess: (updated) => {
          setForm(updated)
          setAddMaterialId(null)
          setAddQty(1)
        },
      },
    )
  }
  function handleRemoveMaterial(materialId: number) {
    if (!selected) return
    removeMaterialMutation.mutate(
      { id: selected.maintenance_order_id, materialId },
      { onSuccess: (updated) => setForm(updated) },
    )
  }

  const currentMaterials = form.materials ?? []
  const availableMaterials = (materials ?? [])
    .filter((m) => !currentMaterials.some((cm) => cm.material_id === m.material_id))
    .map((m) => ({ id: m.material_id, label: `${m.internal_code} — ${m.short_description}` }))

  return (
    <>
      <DataTablePage
        title="Maintenance Orders"
        headers={HEADERS}
        items={filtered}
        getId={(o) => o.maintenance_order_id}
        isLoading={isLoading}
        error={error ? (error as Error).message : undefined}
        onRowClick={openModal}
        renderRow={(o) => ({
          name: (
            <>
              <strong>{o.order_name}</strong>
              <br />
              <small style={{ color: 'var(--cds-text-secondary)' }}>{o.short_description}</small>
            </>
          ),
          equipment: o.equipment_name,
          location: o.location_name ?? '—',
          assigned: o.assigned_to_name ?? <span style={{ color: 'var(--cds-text-secondary)' }}>Unassigned</span>,
          status: <StatusTag status={o.status} colorMap={STATUS_COLORS} />,
          dates: `${o.request_date} → ${o.execution_date ?? '—'}`,
        })}
        toolbar={
          <>
            <TableToolbarSearch persistent placeholder="Search orders…" onChange={(_e, value) => setSearch(value ?? '')} />
            <Dropdown
              id="mo-status-filter"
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
          title={selected.order_name}
          label="Maintenance Order"
          onSave={handleSave}
          saveLoading={updateMutation.isPending}
          onDelete={handleDelete}
          deleteLoading={deleteMutation.isPending}
          errorMessage={updateMutation.error ? (updateMutation.error as Error).message : null}
        >
          <TextInput id="mo-name" labelText="Order name" value={form.order_name ?? ''} onChange={(e) => setForm({ ...form, order_name: e.target.value })} />
          <TextInput id="mo-equipment" labelText="Equipment" value={form.equipment_name ?? ''} onChange={(e) => setForm({ ...form, equipment_name: e.target.value })} />
          <TextInput id="mo-requestor" labelText="Requestor" value={selected.requestor_name ?? '—'} readOnly />
          <TextInput id="mo-request-date" labelText="Request date" value={selected.request_date} readOnly />
          <Select id="mo-status" labelText="Status" value={form.status ?? ''} onChange={(e) => setForm({ ...form, status: e.target.value })}>
            {STATUSES.map((s) => (
              <SelectItem key={s} value={s} text={s} />
            ))}
          </Select>
          <Select
            id="mo-location"
            labelText="Location"
            value={form.location_id ?? ''}
            onChange={(e) => setForm({ ...form, location_id: Number(e.target.value) })}
          >
            {locations?.map((l) => (
              <SelectItem key={l.location_id} value={l.location_id} text={l.name} />
            ))}
          </Select>
          <Select
            id="mo-assigned"
            labelText="Assigned to"
            value={form.assigned_to_id ?? ''}
            onChange={(e) => setForm({ ...form, assigned_to_id: e.target.value ? Number(e.target.value) : null })}
          >
            <SelectItem value="" text="— Unassigned —" />
            {users?.map((u) => (
              <SelectItem key={u.user_id} value={u.user_id} text={u.name} />
            ))}
          </Select>
          <TextInput
            id="mo-execution"
            labelText="Execution date"
            type="date"
            value={form.execution_date ?? ''}
            onChange={(e) => setForm({ ...form, execution_date: e.target.value })}
          />

          <RelationManager
            title="Materials Used"
            items={currentMaterials.map((m) => ({
              id: m.material_id,
              label: `${m.material_code} — ${m.short_description} (qty: ${m.quantity_used})`,
            }))}
            onRemove={handleRemoveMaterial}
            removeLoading={removeMaterialMutation.isPending}
            options={availableMaterials}
            selectedOptionId={addMaterialId}
            onSelectOption={setAddMaterialId}
            extraFields={
              <NumberInput
                id="mo-add-qty"
                label="Qty"
                min={0.01}
                step={0.01}
                value={addQty}
                onChange={(_e, { value }) => setAddQty(Number(value))}
              />
            }
            onAdd={handleAddMaterial}
            addLoading={addMaterialMutation.isPending}
          />
        </EntityModal>
      )}
    </>
  )
}
