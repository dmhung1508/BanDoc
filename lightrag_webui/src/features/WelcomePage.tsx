import { useCallback, useEffect, useState } from 'react'
import { BookOpen, Upload, Library, Plus, FolderOpen, ArrowRight, Trash2, Loader2 } from 'lucide-react'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/Card'
import Button from '@/components/ui/Button'
import { useWorkspacesStore, Workspace } from '@/stores/workspaces'
import { useSettingsStore } from '@/stores/settings'
import { useTranslation } from 'react-i18next'
import {
    AlertDialog,
    AlertDialogAction,
    AlertDialogCancel,
    AlertDialogContent,
    AlertDialogDescription,
    AlertDialogFooter,
    AlertDialogHeader,
    AlertDialogTitle,
} from "@/components/ui/AlertDialog"
import { toast } from 'sonner'

interface WelcomePageProps {
    onNavigateToDocuments?: () => void
}

const WelcomePage = ({ onNavigateToDocuments }: WelcomePageProps) => {
    const { t } = useTranslation()
    const workspaces = useWorkspacesStore((state) => state.workspaces)
    const currentWorkspaceId = useWorkspacesStore((state) => state.currentWorkspaceId)
    const setCurrentWorkspace = useWorkspacesStore((state) => state.setCurrentWorkspace)
    const fetchWorkspaces = useWorkspacesStore((state) => state.fetchWorkspaces)
    const deleteWorkspace = useWorkspacesStore((state) => state.deleteWorkspace)
    const isLoading = useWorkspacesStore((state) => state.isLoading)
    const isInitialized = useWorkspacesStore((state) => state.isInitialized)

    const [deleteDialogOpen, setDeleteDialogOpen] = useState(false)
    const [workspaceToDelete, setWorkspaceToDelete] = useState<Workspace | null>(null)
    const [isDeleting, setIsDeleting] = useState(false)

    // Filter out default workspace for display
    const bookWorkspaces = workspaces.filter(ws => ws.id !== '__default__')

    // Fetch workspaces on mount
    useEffect(() => {
        if (!isInitialized) {
            fetchWorkspaces()
        }
    }, [isInitialized, fetchWorkspaces])

    const handleSelectBook = useCallback((workspace: Workspace) => {
        setCurrentWorkspace(workspace.id)
        useSettingsStore.getState().setCurrentTab('retrieval')
    }, [setCurrentWorkspace])

    const handleUploadNewBook = useCallback(() => {
        // Navigate to documents tab for upload
        useSettingsStore.getState().setCurrentTab('documents')
        onNavigateToDocuments?.()
    }, [onNavigateToDocuments])

    const handleViewAllBooks = useCallback(() => {
        setCurrentWorkspace(null) // Default workspace
        useSettingsStore.getState().setCurrentTab('retrieval')
    }, [setCurrentWorkspace])

    const handleDeleteClick = useCallback((e: React.MouseEvent, workspace: Workspace) => {
        e.stopPropagation()
        setWorkspaceToDelete(workspace)
        setDeleteDialogOpen(true)
    }, [])

    const handleConfirmDelete = useCallback(async () => {
        if (!workspaceToDelete) return

        setIsDeleting(true)
        try {
            await deleteWorkspace(workspaceToDelete.id)
            toast.success(t('welcome.deleteSuccess', { name: workspaceToDelete.name }))
            setDeleteDialogOpen(false)
            setWorkspaceToDelete(null)
        } catch (error) {
            console.error('Error deleting workspace:', error)
            toast.error(t('welcome.deleteError', 'Không thể xóa sách. Vui lòng thử lại.'))
        } finally {
            setIsDeleting(false)
        }
    }, [workspaceToDelete, deleteWorkspace, t])

    if (!isInitialized && isLoading) {
        return (
            <div className="min-h-full flex items-center justify-center">
                <div className="text-center">
                    <Loader2 className="w-8 h-8 animate-spin mx-auto mb-4 text-emerald-500" />
                    <p className="text-muted-foreground">{t('welcome.loading', 'Đang tải...')}</p>
                </div>
            </div>
        )
    }

    return (
        <div className="min-h-full bg-gradient-to-br from-background via-background to-muted/30">
            <div className="container mx-auto px-6 py-10 max-w-6xl">
                {/* Hero Section */}
                <div className="text-center mb-12">
                    <div className="inline-flex items-center justify-center w-20 h-20 rounded-2xl bg-gradient-to-br from-emerald-500 to-teal-600 mb-6 shadow-lg shadow-emerald-500/20">
                        <Library className="w-10 h-10 text-white" />
                    </div>
                    <h1 className="text-4xl font-bold bg-gradient-to-r from-foreground to-foreground/70 bg-clip-text text-transparent mb-3">
                        {t('welcome.title', 'Thư viện Sách của bạn')}
                    </h1>
                    <p className="text-muted-foreground text-lg max-w-2xl mx-auto">
                        {t('welcome.subtitle', 'Chọn một cuốn sách để bắt đầu trò chuyện, hoặc tải sách mới lên để phân tích')}
                    </p>
                </div>

                {/* Quick Actions */}
                <div className="grid md:grid-cols-2 gap-6 mb-12">
                    {/* Upload New Book Card */}
                    <Card className="group cursor-pointer transition-all duration-300 hover:shadow-xl hover:shadow-emerald-500/10 hover:border-emerald-500/50 border-2 border-dashed" onClick={handleUploadNewBook}>
                        <CardContent className="p-8 flex flex-col items-center text-center">
                            <div className="w-16 h-16 rounded-xl bg-gradient-to-br from-blue-500 to-indigo-600 flex items-center justify-center mb-4 group-hover:scale-110 transition-transform shadow-lg shadow-blue-500/20">
                                <Upload className="w-8 h-8 text-white" />
                            </div>
                            <h3 className="text-xl font-semibold mb-2">{t('welcome.uploadBook', 'Tải Sách Mới')}</h3>
                            <p className="text-muted-foreground text-sm">
                                {t('welcome.uploadBookDesc', 'Tải file PDF, TXT hoặc DOCX để tạo knowledge graph và bắt đầu chat')}
                            </p>
                            <Button variant="ghost" className="mt-4 group-hover:bg-blue-500/10 group-hover:text-blue-500">
                                <Plus className="w-4 h-4 mr-2" />
                                {t('welcome.uploadNow', 'Tải lên ngay')}
                            </Button>
                        </CardContent>
                    </Card>

                    {/* Browse All Card */}
                    <Card className="group cursor-pointer transition-all duration-300 hover:shadow-xl hover:shadow-purple-500/10 hover:border-purple-500/50" onClick={handleViewAllBooks}>
                        <CardContent className="p-8 flex flex-col items-center text-center">
                            <div className="w-16 h-16 rounded-xl bg-gradient-to-br from-purple-500 to-pink-600 flex items-center justify-center mb-4 group-hover:scale-110 transition-transform shadow-lg shadow-purple-500/20">
                                <FolderOpen className="w-8 h-8 text-white" />
                            </div>
                            <h3 className="text-xl font-semibold mb-2">{t('welcome.browseAll', 'Xem Tất Cả')}</h3>
                            <p className="text-muted-foreground text-sm">
                                {t('welcome.browseAllDesc', 'Truy cập toàn bộ dữ liệu chung không phân chia theo sách')}
                            </p>
                            <Button variant="ghost" className="mt-4 group-hover:bg-purple-500/10 group-hover:text-purple-500">
                                <ArrowRight className="w-4 h-4 mr-2" />
                                {t('welcome.exploreNow', 'Khám phá')}
                            </Button>
                        </CardContent>
                    </Card>
                </div>

                {/* Book Library Section */}
                {bookWorkspaces.length > 0 && (
                    <div>
                        <div className="flex items-center justify-between mb-6">
                            <h2 className="text-2xl font-semibold flex items-center gap-2">
                                <BookOpen className="w-6 h-6 text-emerald-500" />
                                {t('welcome.yourBooks', 'Sách của bạn')}
                            </h2>
                            <span className="text-sm text-muted-foreground">
                                {bookWorkspaces.length} {t('welcome.books', 'cuốn sách')}
                            </span>
                        </div>

                        <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-4">
                            {bookWorkspaces.map((workspace) => (
                                <Card
                                    key={workspace.id}
                                    className={`group cursor-pointer transition-all duration-300 hover:shadow-lg hover:border-emerald-500/50 relative ${currentWorkspaceId === workspace.id
                                            ? 'border-emerald-500 bg-emerald-500/5 shadow-md'
                                            : ''
                                        }`}
                                    onClick={() => handleSelectBook(workspace)}
                                >
                                    {/* Delete button */}
                                    <Button
                                        variant="ghost"
                                        size="icon"
                                        className="absolute top-2 right-2 opacity-0 group-hover:opacity-100 transition-opacity h-8 w-8 hover:bg-red-500/10 hover:text-red-500"
                                        onClick={(e) => handleDeleteClick(e, workspace)}
                                    >
                                        <Trash2 className="w-4 h-4" />
                                    </Button>

                                    <CardHeader className="pb-2">
                                        <div className="flex items-start justify-between">
                                            <div className="w-10 h-10 rounded-lg bg-gradient-to-br from-amber-500 to-orange-600 flex items-center justify-center shadow-md shadow-amber-500/20">
                                                <BookOpen className="w-5 h-5 text-white" />
                                            </div>
                                            {currentWorkspaceId === workspace.id && (
                                                <span className="text-xs bg-emerald-500 text-white px-2 py-0.5 rounded-full">
                                                    {t('welcome.selected', 'Đang chọn')}
                                                </span>
                                            )}
                                        </div>
                                        <CardTitle className="text-base mt-3 line-clamp-2 group-hover:text-emerald-600 transition-colors pr-8">
                                            {workspace.name}
                                        </CardTitle>
                                        {workspace.description && (
                                            <CardDescription className="text-xs line-clamp-2">
                                                {workspace.description}
                                            </CardDescription>
                                        )}
                                    </CardHeader>
                                    <CardContent className="pt-0">
                                        <div className="flex items-center justify-between text-xs text-muted-foreground">
                                            <span>
                                                {workspace.lastUsed
                                                    ? new Date(workspace.lastUsed).toLocaleDateString('vi-VN')
                                                    : t('welcome.neverUsed', 'Chưa sử dụng')
                                                }
                                            </span>
                                            <Button
                                                size="sm"
                                                variant="ghost"
                                                className="h-7 text-xs opacity-0 group-hover:opacity-100 transition-opacity"
                                            >
                                                {t('welcome.chat', 'Chat')}
                                                <ArrowRight className="w-3 h-3 ml-1" />
                                            </Button>
                                        </div>
                                    </CardContent>
                                </Card>
                            ))}
                        </div>
                    </div>
                )}

                {/* Empty State */}
                {bookWorkspaces.length === 0 && (
                    <Card className="border-dashed border-2 bg-muted/20">
                        <CardContent className="p-12 text-center">
                            <div className="w-16 h-16 rounded-full bg-muted flex items-center justify-center mx-auto mb-4">
                                <BookOpen className="w-8 h-8 text-muted-foreground" />
                            </div>
                            <h3 className="text-lg font-medium mb-2">{t('welcome.noBooks', 'Chưa có sách nào')}</h3>
                            <p className="text-muted-foreground text-sm mb-6 max-w-md mx-auto">
                                {t('welcome.noBooksDesc', 'Bắt đầu bằng cách tải lên cuốn sách đầu tiên của bạn. Hệ thống sẽ phân tích và tạo knowledge graph để bạn có thể trò chuyện với nội dung sách.')}
                            </p>
                            <Button onClick={handleUploadNewBook} className="bg-gradient-to-r from-emerald-500 to-teal-600 hover:from-emerald-600 hover:to-teal-700">
                                <Upload className="w-4 h-4 mr-2" />
                                {t('welcome.uploadFirstBook', 'Tải sách đầu tiên')}
                            </Button>
                        </CardContent>
                    </Card>
                )}

                {/* Refresh button */}
                <div className="flex justify-center mt-8">
                    <Button
                        variant="ghost"
                        onClick={() => fetchWorkspaces()}
                        disabled={isLoading}
                    >
                        {isLoading ? (
                            <Loader2 className="w-4 h-4 mr-2 animate-spin" />
                        ) : null}
                        {t('welcome.refresh', 'Làm mới danh sách')}
                    </Button>
                </div>
            </div>

            {/* Delete Confirmation Dialog */}
            <AlertDialog open={deleteDialogOpen} onOpenChange={setDeleteDialogOpen}>
                <AlertDialogContent>
                    <AlertDialogHeader>
                        <AlertDialogTitle>{t('welcome.confirmDeleteTitle', 'Xác nhận xóa sách')}</AlertDialogTitle>
                        <AlertDialogDescription>
                            {t('welcome.confirmDeleteDesc', 'Bạn có chắc muốn xóa sách "{{name}}"? Tất cả dữ liệu liên quan sẽ bị xóa vĩnh viễn.', { name: workspaceToDelete?.name })}
                        </AlertDialogDescription>
                    </AlertDialogHeader>
                    <AlertDialogFooter>
                        <AlertDialogCancel disabled={isDeleting}>
                            {t('common.cancel', 'Hủy')}
                        </AlertDialogCancel>
                        <AlertDialogAction
                            onClick={handleConfirmDelete}
                            disabled={isDeleting}
                            className="bg-red-500 hover:bg-red-600"
                        >
                            {isDeleting ? (
                                <Loader2 className="w-4 h-4 mr-2 animate-spin" />
                            ) : (
                                <Trash2 className="w-4 h-4 mr-2" />
                            )}
                            {t('common.delete', 'Xóa')}
                        </AlertDialogAction>
                    </AlertDialogFooter>
                </AlertDialogContent>
            </AlertDialog>
        </div>
    )
}

export default WelcomePage
