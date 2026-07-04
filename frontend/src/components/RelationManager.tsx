import type { ReactNode } from 'react'
import { Button, Dropdown } from '@carbon/react'
import { TrashCan } from '@carbon/icons-react'

interface RelationRow {
  id: number
  label: ReactNode
}

interface RelationOption {
  id: number
  label: string
}

interface RelationManagerProps {
  title: string
  items: RelationRow[]
  onRemove: (id: number) => void
  removeLoading?: boolean
  emptyMessage?: string
  /** Selectable, already excludes items already attached. */
  options: RelationOption[]
  selectedOptionId: number | null
  onSelectOption: (id: number | null) => void
  /** Extra inline inputs for the add row (e.g. quantity, unit cost). */
  extraFields?: ReactNode
  onAdd: () => void
  addLoading?: boolean
}

/**
 * Reused across every M2M relation-management section:
 * Vendor<->Locations, Service<->Vendors, MaintenanceOrder<->Materials,
 * PurchaseOrder<->Materials/Services, Agreement<->Materials/Services,
 * PurchaseRequest<->Vendors/Materials/Services.
 */
export default function RelationManager({
  title,
  items,
  onRemove,
  removeLoading,
  emptyMessage = 'None added yet.',
  options,
  selectedOptionId,
  onSelectOption,
  extraFields,
  onAdd,
  addLoading,
}: RelationManagerProps) {
  return (
    <div style={{ marginTop: '1.5rem' }}>
      <h5 style={{ marginBottom: '0.5rem' }}>{title}</h5>
      {items.length === 0 && <p style={{ color: 'var(--cds-text-secondary)', marginBottom: '0.75rem' }}>{emptyMessage}</p>}
      {items.length > 0 && (
        <ul style={{ listStyle: 'none', padding: 0, marginBottom: '0.75rem' }}>
          {items.map((item) => (
            <li
              key={item.id}
              style={{
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'space-between',
                padding: '0.5rem 0.75rem',
                border: '1px solid var(--cds-border-subtle)',
                marginBottom: '0.4rem',
              }}
            >
              <span>{item.label}</span>
              <Button
                kind="ghost"
                size="sm"
                hasIconOnly
                iconDescription="Remove"
                renderIcon={TrashCan}
                disabled={removeLoading}
                onClick={() => onRemove(item.id)}
              />
            </li>
          ))}
        </ul>
      )}
      <div style={{ display: 'flex', gap: '0.5rem', alignItems: 'flex-end', flexWrap: 'wrap' }}>
        <div style={{ flex: '1 1 340px', minWidth: '260px' }}>
          <Dropdown
            id={`${title}-add-select`}
            titleText=""
            label="Select to add…"
            direction="top"
            items={options}
            itemToString={(item) => (item ? item.label : '')}
            selectedItem={options.find((o) => o.id === selectedOptionId) ?? null}
            onChange={(e: { selectedItem: RelationOption | null }) => onSelectOption(e.selectedItem?.id ?? null)}
          />
        </div>
        {extraFields}
        <Button kind="tertiary" size="md" disabled={!selectedOptionId || addLoading} onClick={onAdd}>
          {addLoading ? 'Adding…' : 'Add'}
        </Button>
      </div>
    </div>
  )
}
