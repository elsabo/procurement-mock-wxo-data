import type { ReactNode } from 'react'
import { ComposedModal, ModalHeader, ModalBody, ModalFooter, Button, InlineNotification } from '@carbon/react'

interface EntityModalProps {
  open: boolean
  onClose: () => void
  title: string
  label?: string
  onSave: () => void
  saveLoading?: boolean
  saveDisabled?: boolean
  onDelete?: () => void
  deleteLoading?: boolean
  errorMessage?: string | null
  children: ReactNode
}

/** Generic view/edit modal used by every entity page: form fields + optional relation sections + Save/Delete. */
export default function EntityModal({
  open,
  onClose,
  title,
  label,
  onSave,
  saveLoading,
  saveDisabled,
  onDelete,
  deleteLoading,
  errorMessage,
  children,
}: EntityModalProps) {
  return (
    <ComposedModal open={open} onClose={onClose} size="lg">
      <ModalHeader label={label} title={title} />
      <ModalBody hasForm hasScrollingContent>
        {errorMessage && (
          <InlineNotification kind="error" title="Something went wrong" subtitle={errorMessage} lowContrast style={{ marginBottom: '1rem' }} />
        )}
        {children}
      </ModalBody>
      <ModalFooter>
        {onDelete && (
          <Button kind="danger--ghost" onClick={onDelete} disabled={deleteLoading}>
            {deleteLoading ? 'Deleting…' : 'Delete'}
          </Button>
        )}
        <div style={{ flex: 1 }} />
        <Button kind="secondary" onClick={onClose}>
          Cancel
        </Button>
        <Button kind="primary" onClick={onSave} disabled={saveDisabled || saveLoading}>
          {saveLoading ? 'Saving…' : 'Save changes'}
        </Button>
      </ModalFooter>
    </ComposedModal>
  )
}
