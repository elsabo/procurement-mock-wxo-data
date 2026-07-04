import { useMemo, useState } from 'react'
import { TableToolbarSearch, Dropdown, TextInput, TextArea, Select, SelectItem, NumberInput } from '@carbon/react'
import DataTablePage from '../components/DataTablePage'
import EntityModal from '../components/EntityModal'
import RelationManager from '../components/RelationManager'
import StatusTag from '../components/StatusTag'
import {
  useMaintenanceOrders,
  useCreateMaintenanceOrder,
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
const NEW_ORDER: Partial<MaintenanceOrder> = { status: 'Pending', request_date: new Date().toISOString().slice(0, 10) }

export default function MaintenanceOrdersPage() {
  const [search, setSearch] = useState('')
  const [statusFilter, setStatusFilter] = useState<string | null>(null)
  const [selected, setSelected] = useState<MaintenanceOrder | null>(null)
  const [isCreating, setIsCreating] = useState(false)
  const [form, setForm] = useState<Partial<MaintenanceOrder>>({})
  const [addMaterialId, setAddMaterialId] = useState<number | null>(null)
  const [addQty, setAddQty] = useState(1)

  const { data, isLoading, error } = useMaintenanceOrders(statusFilter ? { status: statusFilter } : {})
  const { data: locations } = useLocations()
  const { data: users } = useUsers()
  const { data: materials } = useMaterials()
  const createMutation = useCreateMaintenanceOrder()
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

  const isModalOpen = !!selected || isCreating
  const canSave =
    !!form.order_name && !!form.short_description && !!form.equipment_name && !!form.location_id && (isCreating ? !!form.requestor_id : true)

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
        onAddNew={openCreateModal}
        addNewLabel="Add maintenance order"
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

      {isModalOpen && (
        <EntityModal
          open={isModalOpen}
          onClose={closeModal}
          title={isCreating ? 'New Maintenance Order' : (selected as MaintenanceOrder).order_name}
          label="Maintenance Order"
          onSave={handleSave}
          saveLoading={createMutation.isPending || updateMutation.isPending}
          saveDisabled={isCreating && !canSave}
          onDelete={isCreating ? undefined : handleDelete}
          deleteLoading={deleteMutation.isPending}
          errorMessage={(createMutation.error as Error)?.message ?? (updateMutation.error as Error)?.message ?? null}
        >
          <TextInput id="mo-name" labelText="Order name" value={form.order_name ?? ''} onChange={(e) => setForm({ ...form, order_name: e.target.value })} />
          <TextInput id="mo-equipment" labelText="Equipment" value={form.equipment_name ?? ''} onChange={(e) => setForm({ ...form, equipment_name: e.target.value })} />
          <TextInput
            id="mo-short"
            labelText="Short description"
            value={form.short_description ?? ''}
            onChange={(e) => setForm({ ...form, short_description: e.target.value })}
          />
          <TextArea
            id="mo-long"
            labelText="Long description"
            value={form.long_description ?? ''}
            onChange={(e) => setForm({ ...form, long_description: e.target.value })}
          />
          {isCreating ? (
            <>
              <Select
                id="mo-requestor"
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
                id="mo-request-date-new"
                labelText="Request date"
                type="date"
                value={form.request_date ?? ''}
                onChange={(e) => setForm({ ...form, request_date: e.target.value })}
              />
            </>
          ) : (
            <>
              <TextInput id="mo-requestor" labelText="Requestor" value={selected?.requestor_name ?? '—'} readOnly />
              <TextInput id="mo-request-date" labelText="Request date" value={selected?.request_date ?? ''} readOnly />
            </>
          )}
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
            <SelectItem value="" text="— Select location —" />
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

          {!isCreating && (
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
                <div style={{ width: '110px' }}>
                  <NumberInput
                    id="mo-add-qty"
                    label="Qty"
                    min={0.01}
                    step={0.01}
                    value={addQty}
                    onChange={(_e, { value }) => setAddQty(Number(value))}
                  />
                </div>
              }
              onAdd={handleAddMaterial}
              addLoading={addMaterialMutation.isPending}
            />
          )}
        </EntityModal>
      )}
    </>
  )
}
