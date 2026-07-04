import { useMemo, useState } from 'react'
import { TableToolbarSearch, Dropdown, TextInput, Select, SelectItem } from '@carbon/react'
import DataTablePage from '../components/DataTablePage'
import EntityModal from '../components/EntityModal'
import StatusTag from '../components/StatusTag'
import { useVouchers, useUpdateVoucher, useDeleteVoucher } from '../api/vouchers'
import type { Voucher } from '../api/types'

const HEADERS = [
  { key: 'qr', header: 'QR Code' },
  { key: 'recipient', header: 'Recipient' },
  { key: 'material', header: 'Material' },
  { key: 'issued', header: 'Issue Date' },
  { key: 'expiry', header: 'Expiry Date' },
  { key: 'status', header: 'Status' },
]

const STATUSES = ['Active', 'Used', 'Expired', 'Cancelled']

export default function VouchersPage() {
  const [search, setSearch] = useState('')
  const [statusFilter, setStatusFilter] = useState<string | null>(null)
  const [selected, setSelected] = useState<Voucher | null>(null)
  const [form, setForm] = useState<Partial<Voucher>>({})

  const { data, isLoading, error } = useVouchers(statusFilter ? { status: statusFilter } : {})
  const updateMutation = useUpdateVoucher()
  const deleteMutation = useDeleteVoucher()

  const filtered = useMemo(() => {
    if (!data) return []
    const q = search.trim().toLowerCase()
    if (!q) return data
    return data.filter((v) => v.qr_code.toLowerCase().includes(q))
  }, [data, search])

  function openModal(v: Voucher) {
    setSelected(v)
    setForm(v)
  }
  function closeModal() {
    setSelected(null)
    setForm({})
  }
  function handleSave() {
    if (!selected) return
    updateMutation.mutate(
      { id: selected.voucher_id, data: { status: form.status, expiry_date: form.expiry_date } },
      { onSuccess: closeModal },
    )
  }
  function handleDelete() {
    if (!selected) return
    if (!confirm(`Delete voucher "${selected.qr_code}"?`)) return
    deleteMutation.mutate(selected.voucher_id, { onSuccess: closeModal })
  }

  return (
    <>
      <DataTablePage
        title="Vouchers"
        headers={HEADERS}
        items={filtered}
        getId={(v) => v.voucher_id}
        isLoading={isLoading}
        error={error ? (error as Error).message : undefined}
        onRowClick={openModal}
        renderRow={(v) => ({
          qr: <code>{v.qr_code.slice(0, 20)}</code>,
          recipient: v.user_name ?? '—',
          material: v.material_name ?? '—',
          issued: v.issue_date,
          expiry: v.expiry_date,
          status: (
            <StatusTag
              status={v.status}
              colorMap={{ Active: 'green', Used: 'gray', Expired: 'red' }}
            />
          ),
        })}
        toolbar={
          <>
            <TableToolbarSearch persistent placeholder="Search QR code…" onChange={(_e, value) => setSearch(value ?? '')} />
            <Dropdown
              id="voucher-status-filter"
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
          title={selected.qr_code}
          label="Voucher"
          onSave={handleSave}
          saveLoading={updateMutation.isPending}
          onDelete={handleDelete}
          deleteLoading={deleteMutation.isPending}
          errorMessage={updateMutation.error ? (updateMutation.error as Error).message : null}
        >
          <TextInput id="v-recipient" labelText="Recipient" value={selected.user_name ?? '—'} readOnly />
          <TextInput id="v-material" labelText="Material" value={selected.material_name ?? '—'} readOnly />
          <TextInput id="v-issued" labelText="Issue date" value={selected.issue_date} readOnly />
          <Select id="v-status" labelText="Status" value={form.status ?? ''} onChange={(e) => setForm({ ...form, status: e.target.value })}>
            {STATUSES.map((s) => (
              <SelectItem key={s} value={s} text={s} />
            ))}
          </Select>
          <TextInput
            id="v-expiry"
            labelText="Expiry date"
            type="date"
            value={form.expiry_date ?? ''}
            onChange={(e) => setForm({ ...form, expiry_date: e.target.value })}
          />
        </EntityModal>
      )}
    </>
  )
}
