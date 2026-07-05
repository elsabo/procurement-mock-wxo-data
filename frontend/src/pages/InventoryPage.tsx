import { useMemo, useState } from 'react'
import { TableToolbarSearch, Dropdown, TextInput, Select, SelectItem } from '@carbon/react'
import DataTablePage from '../components/DataTablePage'
import EntityModal from '../components/EntityModal'
import StatusTag from '../components/StatusTag'
import { useCreateInventoryItem, useUpdateInventoryItem, useDeleteInventoryItem } from '../api/inventory'
import { useMaterials } from '../api/materials'
import { useLocations } from '../api/locations'
import { api, toQuery } from '../api/client'
import { useQuery } from '@tanstack/react-query'
import type { InventoryItem } from '../api/types'

const HEADERS = [
  { key: 'material', header: 'Material' },
  { key: 'unit', header: 'Unit' },
  { key: 'location', header: 'Location' },
  { key: 'quantity', header: 'Quantity' },
  { key: 'reorder', header: 'Reorder Point' },
  { key: 'status', header: 'Status' },
]

const STOCK_FILTERS = ['All Items', 'Low Stock Only']
const NEW_INVENTORY_ITEM: Partial<InventoryItem> = { quantity: 0, reorder_point: 0 }

export default function InventoryPage() {
  const [search, setSearch] = useState('')
  const [stockFilter, setStockFilter] = useState('All Items')
  const [selected, setSelected] = useState<InventoryItem | null>(null)
  const [isCreating, setIsCreating] = useState(false)
  const [form, setForm] = useState<Partial<InventoryItem>>({})

  // `low_stock` has a Flask type=bool quirk: any non-empty string is truthy,
  // so the param must be entirely omitted rather than sent as "false".
  const { data, isLoading, error } = useQuery({
    queryKey: ['inventory', stockFilter],
    queryFn: () => api.get<InventoryItem[]>(`/inventory${toQuery(stockFilter === 'Low Stock Only' ? { low_stock: true } : {})}`),
  })
  const { data: materials } = useMaterials()
  const { data: locations } = useLocations()
  const createMutation = useCreateInventoryItem()
  const updateMutation = useUpdateInventoryItem()
  const deleteMutation = useDeleteInventoryItem()

  const filtered = useMemo(() => {
    if (!data) return []
    const q = search.trim().toLowerCase()
    if (!q) return data
    return data.filter(
      (item) => (item.material_code ?? '').toLowerCase().includes(q) || (item.material_name ?? '').toLowerCase().includes(q),
    )
  }, [data, search])

  function openModal(item: InventoryItem) {
    setSelected(item)
    setForm(item)
  }
  function openCreateModal() {
    setIsCreating(true)
    setForm(NEW_INVENTORY_ITEM)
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
      updateMutation.mutate({ id: selected.inventory_id, data: form }, { onSuccess: closeModal })
    }
  }
  function handleDelete() {
    if (!selected) return
    if (!confirm(`Delete this inventory record?`)) return
    deleteMutation.mutate(selected.inventory_id, { onSuccess: closeModal })
  }

  const isModalOpen = !!selected || isCreating
  const canSave = !!form.material_id && !!form.location_id

  return (
    <>
      <DataTablePage
        title="Inventory"
        headers={HEADERS}
        items={filtered}
        getId={(i) => i.inventory_id}
        isLoading={isLoading}
        error={error ? (error as Error).message : undefined}
        onRowClick={openModal}
        onAddNew={openCreateModal}
        addNewLabel="Add inventory item"
        renderRow={(item) => ({
          material: (
            <>
              <strong>{item.material_code}</strong>
              <br />
              <small style={{ color: 'var(--cds-text-secondary)' }}>{item.material_name}</small>
            </>
          ),
          unit: item.unit_of_measure ?? '—',
          location: item.location_name ?? '—',
          quantity: item.quantity,
          reorder: item.reorder_point,
          status: <StatusTag status={item.status} colorMap={{ 'Low Stock': 'red', OK: 'green' }} />,
        })}
        toolbar={
          <>
            <TableToolbarSearch persistent placeholder="Search materials…" onChange={(_e, value) => setSearch(value ?? '')} />
            <Dropdown
              id="stock-filter"
              titleText=""
              label="All Items"
              items={STOCK_FILTERS}
              selectedItem={stockFilter}
              onChange={(e: { selectedItem: string }) => setStockFilter(e.selectedItem)}
            />
          </>
        }
      />

      {isModalOpen && (
        <EntityModal
          open={isModalOpen}
          onClose={closeModal}
          title={isCreating ? 'New Inventory Item' : `${(selected as InventoryItem).material_code} @ ${(selected as InventoryItem).location_name}`}
          label="Inventory"
          onSave={handleSave}
          saveLoading={createMutation.isPending || updateMutation.isPending}
          saveDisabled={isCreating && !canSave}
          onDelete={isCreating ? undefined : handleDelete}
          deleteLoading={deleteMutation.isPending}
          errorMessage={(createMutation.error as Error)?.message ?? (updateMutation.error as Error)?.message ?? null}
        >
          <Select
            id="inv-material"
            labelText="Material"
            value={form.material_id ?? ''}
            onChange={(e) => setForm({ ...form, material_id: Number(e.target.value) })}
          >
            <SelectItem value="" text="— Select material —" />
            {materials?.map((m) => (
              <SelectItem key={m.material_id} value={m.material_id} text={`${m.internal_code} — ${m.short_description}`} />
            ))}
          </Select>
          <Select
            id="inv-location"
            labelText="Location"
            value={form.location_id ?? ''}
            onChange={(e) => setForm({ ...form, location_id: Number(e.target.value) })}
          >
            <SelectItem value="" text="— Select location —" />
            {locations?.map((l) => (
              <SelectItem key={l.location_id} value={l.location_id} text={l.name} />
            ))}
          </Select>
          <TextInput
            id="inv-qty"
            labelText="Quantity"
            type="number"
            value={form.quantity ?? ''}
            onChange={(e) => setForm({ ...form, quantity: Number(e.target.value) })}
          />
          <TextInput
            id="inv-reorder"
            labelText="Reorder point"
            type="number"
            value={form.reorder_point ?? ''}
            onChange={(e) => setForm({ ...form, reorder_point: Number(e.target.value) })}
          />
        </EntityModal>
      )}
    </>
  )
}
