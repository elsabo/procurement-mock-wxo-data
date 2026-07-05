import { useMemo, useState, type ReactNode } from 'react'
import {
  DataTable,
  Table,
  TableHead,
  TableRow,
  TableHeader,
  TableBody,
  TableCell,
  TableContainer,
  TableToolbar,
  TableToolbarContent,
  Button,
  Pagination,
  InlineLoading,
  InlineNotification,
} from '@carbon/react'
import { Add } from '@carbon/icons-react'

interface DataTablePageProps<T> {
  title: string
  headers: { key: string; header: string }[]
  /** Already search/filtered, unpaginated. */
  items: T[]
  getId: (item: T) => number | string
  /** Maps each header key to its rendered cell content for one row. */
  renderRow: (item: T) => Record<string, ReactNode>
  onRowClick?: (item: T) => void
  /** Search input / dropdown filters, rendered in the table toolbar. */
  toolbar?: ReactNode
  /** Shows an "Add new" button in the toolbar when provided. */
  onAddNew?: () => void
  addNewLabel?: string
  isLoading?: boolean
  error?: string
  emptyMessage?: string
}

export default function DataTablePage<T>({
  title,
  headers,
  items,
  getId,
  renderRow,
  onRowClick,
  toolbar,
  onAddNew,
  addNewLabel = 'Add new',
  isLoading,
  error,
  emptyMessage = 'No records found.',
}: DataTablePageProps<T>) {
  const [page, setPage] = useState(1)
  const [pageSize, setPageSize] = useState(10)

  const itemById = useMemo(() => {
    const map = new Map<string, T>()
    for (const item of items) map.set(String(getId(item)), item)
    return map
  }, [items, getId])

  const pageItems = useMemo(() => {
    const start = (page - 1) * pageSize
    return items.slice(start, start + pageSize)
  }, [items, page, pageSize])

  const rows = pageItems.map((item) => ({
    id: String(getId(item)),
    ...renderRow(item),
  }))

  if (isLoading) return <InlineLoading description={`Loading ${title.toLowerCase()}…`} />
  if (error) {
    return <InlineNotification kind="error" title={`Failed to load ${title.toLowerCase()}`} subtitle={error} lowContrast />
  }

  return (
    <div>
      <h1 style={{ marginBottom: '1rem' }}>{title}</h1>
      <DataTable rows={rows} headers={headers}>
        {({ rows: tableRows, headers: tableHeaders, getHeaderProps, getRowProps, getTableProps, getTableContainerProps }) => (
          <TableContainer {...getTableContainerProps()}>
            {(toolbar || onAddNew) && (
              <TableToolbar>
                <TableToolbarContent>
                  {toolbar}
                  {onAddNew && (
                    <Button renderIcon={Add} onClick={onAddNew}>
                      {addNewLabel}
                    </Button>
                  )}
                </TableToolbarContent>
              </TableToolbar>
            )}
            <Table {...getTableProps()}>
              <TableHead>
                <TableRow>
                  {tableHeaders.map((header) => (
                    <TableHeader {...getHeaderProps({ header })} key={header.key}>
                      {header.header}
                    </TableHeader>
                  ))}
                </TableRow>
              </TableHead>
              <TableBody>
                {tableRows.length === 0 && (
                  <TableRow>
                    <TableCell colSpan={tableHeaders.length + 1}>{emptyMessage}</TableCell>
                  </TableRow>
                )}
                {tableRows.map((row) => (
                  <TableRow
                    {...getRowProps({ row })}
                    key={row.id}
                    onClick={() => {
                      const item = itemById.get(row.id)
                      if (item && onRowClick) onRowClick(item)
                    }}
                    style={{ cursor: onRowClick ? 'pointer' : undefined }}
                  >
                    {row.cells.map((cell) => (
                      <TableCell key={cell.id}>{cell.value}</TableCell>
                    ))}
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          </TableContainer>
        )}
      </DataTable>
      <Pagination
        page={page}
        pageSize={pageSize}
        pageSizes={[10, 20, 50, 100]}
        totalItems={items.length}
        onChange={({ page: newPage, pageSize: newPageSize }) => {
          setPage(newPage)
          setPageSize(newPageSize)
        }}
      />
    </div>
  )
}
