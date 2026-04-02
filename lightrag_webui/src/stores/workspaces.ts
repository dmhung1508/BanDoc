import { create } from 'zustand'
import { createSelectors } from '@/lib/utils'
import {
    getWorkspaces,
    createWorkspace as apiCreateWorkspace,
    updateWorkspace as apiUpdateWorkspace,
    updateWorkspaceLastUsed,
    deleteWorkspace as apiDeleteWorkspace,
    WorkspaceData
} from '@/api/lightrag'

export interface Workspace {
    id: string
    name: string // Display name (usually book title)
    description?: string
    createdAt?: string
    documentCount?: number
    lastUsed?: string
}

interface WorkspacesState {
    workspaces: Workspace[]
    currentWorkspaceId: string | null // null means default/global workspace
    isLoading: boolean
    isInitialized: boolean

    // Actions
    fetchWorkspaces: () => Promise<void>
    addWorkspace: (workspace: Omit<Workspace, 'id' | 'createdAt'>) => Promise<string>
    updateWorkspace: (id: string, updates: Partial<Omit<Workspace, 'id' | 'createdAt'>>) => Promise<void>
    deleteWorkspace: (id: string) => Promise<boolean>
    setCurrentWorkspace: (id: string | null) => void
    getCurrentWorkspace: () => Workspace | null
    getWorkspaceById: (id: string) => Workspace | null
    updateLastUsed: (id: string) => void
}

// Generate workspace ID from name (URL-safe)
const generateWorkspaceId = (name: string) => {
    const baseId = name
        .toLowerCase()
        .normalize('NFD')
        .replace(/[\u0300-\u036f]/g, '') // Remove diacritics
        .replace(/[^a-z0-9]+/g, '_') // Replace non-alphanumeric with underscore
        .replace(/^_+|_+$/g, '') // Trim underscores
        .substring(0, 50) // Limit length

    // Add timestamp to ensure uniqueness
    return `${baseId}_${Date.now().toString(36)}`
}

// Default workspace for global/shared data
const defaultWorkspace: Workspace = {
    id: '__default__',
    name: 'Tất cả (Mặc định)',
    description: 'Workspace mặc định chứa tất cả dữ liệu chung',
    createdAt: undefined,
    documentCount: 0
}

// Convert API data to local Workspace format
const convertToWorkspace = (data: WorkspaceData): Workspace => ({
    id: data.id,
    name: data.name,
    description: data.description,
    createdAt: data.created_at,
    documentCount: data.document_count,
    lastUsed: data.last_used
})

const useWorkspacesStoreBase = create<WorkspacesState>()(
    (set, get) => ({
        workspaces: [defaultWorkspace],
        currentWorkspaceId: null, // Start with default workspace
        isLoading: false,
        isInitialized: false,

        fetchWorkspaces: async () => {
            set({ isLoading: true })
            try {
                const data = await getWorkspaces()
                const workspaces = data.map(convertToWorkspace)
                const firstBookWorkspaceId = workspaces[0]?.id ?? null
                const currentWorkspaceId = get().currentWorkspaceId
                const hasCurrentWorkspace = currentWorkspaceId
                    ? workspaces.some((workspace) => workspace.id === currentWorkspaceId)
                    : false

                set({
                    workspaces: [defaultWorkspace, ...workspaces],
                    currentWorkspaceId: hasCurrentWorkspace ? currentWorkspaceId : firstBookWorkspaceId,
                    isInitialized: true
                })
            } catch (error) {
                console.error('Error fetching workspaces:', error)
                // Keep default workspace on error
                set({ isInitialized: true })
            } finally {
                set({ isLoading: false })
            }
        },

        addWorkspace: async (workspace) => {
            const id = generateWorkspaceId(workspace.name)
            try {
                await apiCreateWorkspace({
                    id,
                    name: workspace.name,
                    description: workspace.description
                })

                const newWorkspace: Workspace = {
                    ...workspace,
                    id,
                    createdAt: new Date().toISOString(),
                    lastUsed: new Date().toISOString()
                }
                set((state) => ({
                    workspaces: [...state.workspaces, newWorkspace]
                }))
                return id
            } catch (error) {
                console.error('Error creating workspace:', error)
                throw error
            }
        },

        updateWorkspace: async (id, updates) => {
            try {
                await apiUpdateWorkspace(id, {
                    name: updates.name,
                    description: updates.description
                })
                set((state) => ({
                    workspaces: state.workspaces.map((ws) =>
                        ws.id === id ? { ...ws, ...updates } : ws
                    )
                }))
            } catch (error) {
                console.error('Error updating workspace:', error)
                throw error
            }
        },

        deleteWorkspace: async (id) => {
            // Cannot delete default workspace
            if (id === '__default__') return false

            try {
                await apiDeleteWorkspace(id)
                set((state) => ({
                    workspaces: state.workspaces.filter((ws) => ws.id !== id),
                    currentWorkspaceId: state.currentWorkspaceId === id
                        ? (state.workspaces.find((ws) => ws.id !== '__default__' && ws.id !== id)?.id ?? null)
                        : state.currentWorkspaceId
                }))
                return true
            } catch (error) {
                console.error('Error deleting workspace:', error)
                throw error
            }
        },

        setCurrentWorkspace: (id) => {
            set({ currentWorkspaceId: id })
            // Update last used
            if (id && id !== '__default__') {
                get().updateLastUsed(id)
            }
        },

        getCurrentWorkspace: () => {
            const state = get()
            if (!state.currentWorkspaceId) return null
            return state.workspaces.find((ws) => ws.id === state.currentWorkspaceId) || null
        },

        getWorkspaceById: (id) => {
            const state = get()
            return state.workspaces.find((ws) => ws.id === id) || null
        },

        updateLastUsed: (id) => {
            // Update in database (fire and forget)
            updateWorkspaceLastUsed(id).catch(console.warn)

            // Update local state
            set((state) => ({
                workspaces: state.workspaces.map((ws) =>
                    ws.id === id ? { ...ws, lastUsed: new Date().toISOString() } : ws
                )
            }))
        }
    })
)

const useWorkspacesStore = createSelectors(useWorkspacesStoreBase)

// Helper function to get current workspace ID for API calls
// Returns workspace ID or empty string for default workspace
export const getCurrentWorkspaceForAPI = (): string => {
    const state = useWorkspacesStoreBase.getState()
    if (!state.currentWorkspaceId || state.currentWorkspaceId === '__default__') {
        return '' // Empty string means default/global workspace
    }
    return state.currentWorkspaceId
}

export { useWorkspacesStore }
