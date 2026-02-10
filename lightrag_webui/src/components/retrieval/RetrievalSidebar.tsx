import { useState } from 'react'
import QuerySettings from '@/components/retrieval/QuerySettings'
import CharacterManager from '@/components/retrieval/CharacterManager'
import { Settings, User } from 'lucide-react'
import { useTranslation } from 'react-i18next'
import { cn } from '@/lib/utils'

type SidebarTab = 'settings' | 'characters'

export default function RetrievalSidebar() {
    const { t } = useTranslation()
    const [activeTab, setActiveTab] = useState<SidebarTab>('settings')

    return (
        <div className="flex shrink-0 flex-col w-[280px] h-full">
            {/* Custom Tab List */}
            <div className="flex w-full rounded-lg bg-muted p-1 h-9 mb-2">
                <button
                    onClick={() => setActiveTab('settings')}
                    className={cn(
                        "flex-1 flex items-center justify-center gap-1.5 text-xs rounded-md transition-colors",
                        activeTab === 'settings'
                            ? "bg-background text-foreground shadow-sm"
                            : "text-muted-foreground hover:text-foreground"
                    )}
                >
                    <Settings className="size-3.5" />
                    {t('retrievePanel.sidebar.settings', 'Cài đặt')}
                </button>
                <button
                    onClick={() => setActiveTab('characters')}
                    className={cn(
                        "flex-1 flex items-center justify-center gap-1.5 text-xs rounded-md transition-colors",
                        activeTab === 'characters'
                            ? "bg-background text-foreground shadow-sm"
                            : "text-muted-foreground hover:text-foreground"
                    )}
                >
                    <User className="size-3.5" />
                    {t('retrievePanel.sidebar.characters', 'Nhân vật')}
                </button>
            </div>

            {/* Tab Content */}
            <div className="flex-1 overflow-hidden">
                {activeTab === 'settings' && <QuerySettings />}
                {activeTab === 'characters' && <CharacterManager />}
            </div>
        </div>
    )
}
