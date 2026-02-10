import { useWorkspacesStore } from '@/stores/workspaces'
import { useTranslation } from 'react-i18next'
import {
    Select,
    SelectContent,
    SelectGroup,
    SelectItem,
    SelectLabel,
    SelectTrigger,
    SelectValue
} from '@/components/ui/Select'
import { Tooltip, TooltipContent, TooltipProvider, TooltipTrigger } from '@/components/ui/Tooltip'
import { Book, FolderOpen } from 'lucide-react'

interface WorkspaceSelectorProps {
    className?: string
    compact?: boolean
}

export default function WorkspaceSelector({ className, compact = false }: WorkspaceSelectorProps) {
    const { t } = useTranslation()
    const workspaces = useWorkspacesStore((state) => state.workspaces)
    const currentWorkspaceId = useWorkspacesStore((state) => state.currentWorkspaceId)
    const setCurrentWorkspace = useWorkspacesStore((state) => state.setCurrentWorkspace)

    const currentWorkspace = workspaces.find((ws) => ws.id === currentWorkspaceId)

    // Sort workspaces: default first, then by lastUsed
    const sortedWorkspaces = [...workspaces].sort((a, b) => {
        if (a.id === '__default__') return -1
        if (b.id === '__default__') return 1
        return (b.lastUsed || 0) - (a.lastUsed || 0)
    })

    return (
        <div className={`flex items-center gap-2 ${className || ''}`}>
            <TooltipProvider>
                <Tooltip>
                    <TooltipTrigger asChild>
                        <div className="flex items-center">
                            <Book className="size-4 text-muted-foreground" />
                        </div>
                    </TooltipTrigger>
                    <TooltipContent side="bottom">
                        <p>{t('workspaces.selectTooltip', 'Chọn sách/workspace để làm việc')}</p>
                    </TooltipContent>
                </Tooltip>
            </TooltipProvider>

            <Select
                value={currentWorkspaceId || '__default__'}
                onValueChange={(value) => setCurrentWorkspace(value === '__default__' ? null : value)}
            >
                <SelectTrigger
                    className={`${compact ? 'h-8 text-xs' : 'h-9 text-sm'} min-w-[180px] max-w-[280px] hover:bg-primary/5 cursor-pointer focus:ring-0 focus:ring-offset-0`}
                >
                    <SelectValue>
                        {currentWorkspace ? (
                            <span className="flex items-center gap-1.5">
                                <FolderOpen className="size-3.5 text-primary" />
                                <span className="truncate">{currentWorkspace.name}</span>
                            </span>
                        ) : (
                            <span className="flex items-center gap-1.5">
                                <FolderOpen className="size-3.5" />
                                <span className="truncate">{t('workspaces.default', 'Tất cả (Mặc định)')}</span>
                            </span>
                        )}
                    </SelectValue>
                </SelectTrigger>
                <SelectContent>
                    <SelectGroup>
                        <SelectLabel className="text-xs text-muted-foreground">
                            {t('workspaces.selectLabel', 'Chọn sách')}
                        </SelectLabel>
                        {sortedWorkspaces.map((workspace) => (
                            <SelectItem key={workspace.id} value={workspace.id}>
                                <span className="flex items-center gap-2">
                                    <FolderOpen className={`size-3.5 ${workspace.id === '__default__' ? 'text-muted-foreground' : 'text-primary'}`} />
                                    <span className="truncate">{workspace.name}</span>
                                </span>
                            </SelectItem>
                        ))}
                    </SelectGroup>
                </SelectContent>
            </Select>
        </div>
    )
}

// Compact badge showing current workspace
export function CurrentWorkspaceBadge() {
    const { t } = useTranslation()
    const workspaces = useWorkspacesStore((state) => state.workspaces)
    const currentWorkspaceId = useWorkspacesStore((state) => state.currentWorkspaceId)

    const currentWorkspace = workspaces.find((ws) => ws.id === currentWorkspaceId)

    if (!currentWorkspace || currentWorkspace.id === '__default__') return null

    return (
        <TooltipProvider>
            <Tooltip>
                <TooltipTrigger asChild>
                    <div className="flex items-center gap-1.5 px-2 py-1 rounded-md bg-primary/10 text-primary text-xs">
                        <Book className="size-3" />
                        <span className="truncate max-w-[150px] font-medium">{currentWorkspace.name}</span>
                    </div>
                </TooltipTrigger>
                <TooltipContent>
                    <p>{t('workspaces.currentWorkspace', 'Đang làm việc với: {{name}}', { name: currentWorkspace.name })}</p>
                </TooltipContent>
            </Tooltip>
        </TooltipProvider>
    )
}
