import { useCharactersStore } from '@/stores/characters'
import { useTranslation } from 'react-i18next'
import {
    Select,
    SelectContent,
    SelectGroup,
    SelectItem,
    SelectTrigger,
    SelectValue
} from '@/components/ui/Select'
import { Tooltip, TooltipContent, TooltipProvider, TooltipTrigger } from '@/components/ui/Tooltip'
import { User, X } from 'lucide-react'
import Button from '@/components/ui/Button'

interface CharacterSelectorProps {
    className?: string
}

export default function CharacterSelector({ className }: CharacterSelectorProps) {
    const { t } = useTranslation()
    const characters = useCharactersStore((state) => state.characters)
    const selectedCharacterId = useCharactersStore((state) => state.selectedCharacterId)
    const selectCharacter = useCharactersStore((state) => state.selectCharacter)

    const selectedCharacter = characters.find((c) => c.id === selectedCharacterId)

    if (characters.length === 0) {
        return null
    }

    return (
        <div className={`flex items-center gap-2 ${className || ''}`}>
            <TooltipProvider>
                <Tooltip>
                    <TooltipTrigger asChild>
                        <div className="flex items-center">
                            <User className="size-4 text-muted-foreground" />
                        </div>
                    </TooltipTrigger>
                    <TooltipContent side="top">
                        <p>{t('characters.selectTooltip', 'Chọn nhân vật để chat với phong cách riêng')}</p>
                    </TooltipContent>
                </Tooltip>
            </TooltipProvider>

            <Select
                value={selectedCharacterId || 'none'}
                onValueChange={(value) => selectCharacter(value === 'none' ? null : value)}
            >
                <SelectTrigger
                    className="h-8 min-w-[140px] max-w-[200px] text-xs hover:bg-primary/5 cursor-pointer focus:ring-0 focus:ring-offset-0"
                >
                    <SelectValue>
                        {selectedCharacter ? (
                            <span className="flex items-center gap-1.5">
                                <span>{selectedCharacter.avatar}</span>
                                <span className="truncate">{selectedCharacter.name}</span>
                            </span>
                        ) : (
                            <span className="text-muted-foreground">
                                {t('characters.selectNone', 'Chat thường')}
                            </span>
                        )}
                    </SelectValue>
                </SelectTrigger>
                <SelectContent>
                    <SelectGroup>
                        <SelectItem value="none">
                            <span className="flex items-center gap-1.5">
                                <span>💬</span>
                                <span>{t('characters.selectNone', 'Chat thường')}</span>
                            </span>
                        </SelectItem>
                        {characters.map((character) => (
                            <SelectItem key={character.id} value={character.id}>
                                <span className="flex items-center gap-1.5">
                                    <span>{character.avatar}</span>
                                    <span>{character.name}</span>
                                </span>
                            </SelectItem>
                        ))}
                    </SelectGroup>
                </SelectContent>
            </Select>

            {selectedCharacter && (
                <TooltipProvider>
                    <Tooltip>
                        <TooltipTrigger asChild>
                            <Button
                                size="icon"
                                variant="ghost"
                                className="size-6"
                                onClick={() => selectCharacter(null)}
                            >
                                <X className="size-3" />
                            </Button>
                        </TooltipTrigger>
                        <TooltipContent side="top">
                            <p>{t('characters.clearSelection', 'Bỏ chọn nhân vật')}</p>
                        </TooltipContent>
                    </Tooltip>
                </TooltipProvider>
            )}
        </div>
    )
}

// Component to display the current character info in chat
export function CurrentCharacterBadge() {
    const { t } = useTranslation()
    const characters = useCharactersStore((state) => state.characters)
    const selectedCharacterId = useCharactersStore((state) => state.selectedCharacterId)
    const selectCharacter = useCharactersStore((state) => state.selectCharacter)

    const selectedCharacter = characters.find((c) => c.id === selectedCharacterId)

    if (!selectedCharacter) return null

    return (
        <div className="flex items-center gap-2 px-3 py-1.5 rounded-full bg-primary/10 text-primary text-xs">
            <span className="text-base">{selectedCharacter.avatar}</span>
            <span className="font-medium">{selectedCharacter.name}</span>
            <TooltipProvider>
                <Tooltip>
                    <TooltipTrigger asChild>
                        <button
                            onClick={() => selectCharacter(null)}
                            className="size-4 flex items-center justify-center rounded-full hover:bg-primary/20 transition-colors"
                        >
                            <X className="size-3" />
                        </button>
                    </TooltipTrigger>
                    <TooltipContent side="top">
                        <p>{t('characters.clearSelection', 'Bỏ chọn nhân vật')}</p>
                    </TooltipContent>
                </Tooltip>
            </TooltipProvider>
        </div>
    )
}
