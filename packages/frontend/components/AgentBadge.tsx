import { Badge } from "@/components/ui/badge"
import { DollarSign, Wrench, FileText } from "lucide-react"
import type { AgentType } from "@/lib/types"

interface AgentBadgeProps {
  agent: AgentType
  variant?: "full" | "compact"
}

const agentConfig = {
  billing: {
    label: "Billing Agent",
    icon: DollarSign,
    className: "bg-blue-500 text-white hover:bg-blue-600",
  },
  technical: {
    label: "Technical Agent",
    icon: Wrench,
    className: "bg-green-500 text-white hover:bg-green-600",
  },
  policy: {
    label: "Policy Agent",
    icon: FileText,
    className: "bg-purple-500 text-white hover:bg-purple-600",
  },
}

export function AgentBadge({ agent, variant = "full" }: AgentBadgeProps) {
  const config = agentConfig[agent]
  const Icon = config.icon

  if (variant === "compact") {
    return (
      <Badge className={config.className} title={config.label}>
        <Icon className="h-3 w-3" />
      </Badge>
    )
  }

  return (
    <Badge className={config.className}>
      <Icon className="mr-1 h-3 w-3" />
      {config.label}
    </Badge>
  )
}

