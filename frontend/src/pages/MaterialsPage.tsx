import { useMemo, useState } from 'react'
import { TableToolbarSearch, TextInput, TextArea, Select, SelectItem, Tag } from '@carbon/react'
import DataTablePage from '../components/DataTablePage'
import EntityModal from '../components/EntityModal'
import { useMaterials, useUpdateMaterial, useDeleteMaterial } from '../api/materials'
import { useVendors } from '../api/vendors'
import type { Material } from '../api/types'

const HEADERS = [
  { key: 'code', header: 'Code' },
  { key: 'description', header: 'Description' },
  { key: 'unit', header: 'Unit' },
  { key: 'vendor', header: 'Vendor' },
]

export default function MaterialsPage() {
  const [search, setSearch] = useState('')
  const [selected, setSelected] = useState<Material | null>(null)
  const [form, setForm] = useState<Partial<Material>>({})

  const { data, isLoading, error } = useMaterials()
  const { data: vendors } = useVendors()
  const updateMutation = useUpdateMaterial()
  const deleteMutation = useDeleteMaterial()

  const filtered = useMemo(() => {
    if (!data) return []
    const q = search.trim().toLowerCase()
    if (!q) return data
    return data.filter((m) => m.internal_code.toLowerCase().includes(q) || m.short_description.toLowerCase().includes(q))
  }, [data, search])

  function openModal(m: Material) {
    setSelected(m)
    setForm(m)
  }
  function closeModal() {
    setSelected(null)
    setForm({})
  }
  function handleSave() {
    if (!selected) return
    updateMutation.mutate({ id: selected.material_id, data: form }, { onSuccess: closeModal })
  }
  function handleDelete() {
    if (!selected) return
    if (!confirm(`Delete material "${selected.internal_code}"?`)) return
    deleteMutation.mutate(selected.material_id, { onSuccess: closeModal })
  }

  return (
    <>
      <DataTablePage
        title="Materials"
        headers={HEADERS}
        items={filtered}
        getId={(m) => m.material_id}
        isLoading={isLoading}
        error={error ? (error as Error).message : undefined}
        onRowClick={openModal}
        renderRow={(m) => ({
          code: <strong>{m.internal_code}</strong>,
          description: (
            <>
              {m.short_description}
              {m.long_description && (
                <>
                  <br />
                  <small style={{ color: 'var(--cds-text-secondary)' }}>
                    {m.long_description.slice(0, 80)}
                    {m.long_description.length > 80 ? '…' : ''}
                  </small>
                </>
              )}
            </>
          ),
          unit: <Tag type="gray">{m.unit_of_measure}</Tag>,
          vendor: m.vendor_name ?? '—',
        })}
        toolbar={<TableToolbarSearch persistent placeholder="Search materials…" onChange={(_e, value) => setSearch(value ?? '')} />}
      />

      {selected && (
        <EntityModal
          open={!!selected}
          onClose={closeModal}
          title={selected.internal_code}
          label="Material"
          onSave={handleSave}
          saveLoading={updateMutation.isPending}
          onDelete={handleDelete}
          deleteLoading={deleteMutation.isPending}
          errorMessage={updateMutation.error ? (updateMutation.error as Error).message : null}
        >
          <TextInput
            id="mat-code"
            labelText="Internal code"
            value={form.internal_code ?? ''}
            onChange={(e) => setForm({ ...form, internal_code: e.target.value })}
          />
          <TextInput
            id="mat-unit"
            labelText="Unit of measure"
            value={form.unit_of_measure ?? ''}
            onChange={(e) => setForm({ ...form, unit_of_measure: e.target.value })}
          />
          <Select
            id="mat-vendor"
            labelText="Vendor"
            value={form.vendor_id ?? ''}
            onChange={(e) => setForm({ ...form, vendor_id: Number(e.target.value) })}
          >
            <SelectItem value="" text="— None —" />
            {vendors?.map((v) => (
              <SelectItem key={v.vendor_id} value={v.vendor_id} text={v.vendor_name} />
            ))}
          </Select>
          <TextInput
            id="mat-short"
            labelText="Short description"
            value={form.short_description ?? ''}
            onChange={(e) => setForm({ ...form, short_description: e.target.value })}
          />
          <TextArea
            id="mat-long"
            labelText="Long description"
            value={form.long_description ?? ''}
            onChange={(e) => setForm({ ...form, long_description: e.target.value })}
          />
          <TextInput
            id="mat-picture"
            labelText="Picture URL"
            value={form.picture_url ?? ''}
            onChange={(e) => setForm({ ...form, picture_url: e.target.value })}
          />
          {form.picture_url && (
            <img src={form.picture_url} alt={form.short_description} style={{ maxWidth: '160px', marginTop: '0.5rem' }} />
          )}
        </EntityModal>
      )}
    </>
  )
}
