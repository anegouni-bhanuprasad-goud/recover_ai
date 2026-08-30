import {
  AlertTriangle,
  CheckCircle,
  IndianRupee,
  Users,
  WalletCards,
} from 'lucide-react'

import StatCard from '../../components/dashboard/StatCard'
import ChartCard from '../../components/dashboard/ChartCard'
import RecoveryTrendChart from '../../components/dashboard/RecoveryTrendChart'
import RiskDistributionChart from '../../components/dashboard/RiskDistributionChart'
import AgentPerformanceChart from '../../components/dashboard/AgentPerformanceChart'

function Dashboard() {
  return (
    <div className="space-y-6">

      {/* Header */}
      <div>
        <h1 className="text-2xl font-bold text-gray-900">
          Manager Dashboard
        </h1>

        <p className="mt-1 text-sm text-gray-500">
          Overview of your loan portfolio and recovery
          operations.
        </p>
      </div>

      {/* KPI Cards */}
      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-5">

        <StatCard
          title="Total Loans"
          value="12,450"
          trend={8.2}
          trendLabel="vs last month"
          icon={WalletCards}
        />

        <StatCard
          title="Active Loans"
          value="8,920"
          trend={4.5}
          trendLabel="vs last month"
          icon={CheckCircle}
        />

        <StatCard
          title="Defaulted Loans"
          value="1,284"
          trend={-3.8}
          trendLabel="vs last month"
          icon={AlertTriangle}
        />

        <StatCard
          title="Recovery Agents"
          value="28"
          trend={2}
          trendLabel="this month"
          icon={Users}
        />

        <StatCard
          title="Recovered Amount"
          value="₹3.42 Cr"
          trend={12.4}
          trendLabel="vs last month"
          icon={IndianRupee}
        />

      </div>

      {/* Recovery Trend */}
      <ChartCard
        title="Recovery Performance"
        description="Monthly recovered amount compared with target."
      >
        <RecoveryTrendChart />
      </ChartCard>

      {/* Lower charts */}
      <div className="grid gap-6 lg:grid-cols-2">

        <ChartCard
          title="Loan Risk Distribution"
          description="Current portfolio distribution based on predicted recovery risk."
        >
          <RiskDistributionChart />
        </ChartCard>

        <ChartCard
          title="Agent Performance"
          description="Cases assigned versus successfully recovered."
        >
          <AgentPerformanceChart />
        </ChartCard>

      </div>

      {/* ML Insight */}
      <div className="rounded-xl border border-gray-200 bg-white p-5 shadow-sm">

        <div className="flex items-start gap-4">

          <div className="rounded-lg bg-gray-100 p-3">
            <AlertTriangle size={22} />
          </div>

          <div>
            <h3 className="font-semibold text-gray-900">
              Recovery Priority Insight
            </h3>

            <p className="mt-1 text-sm leading-6 text-gray-500">
              1,284 loans are currently classified as
              high-risk. These cases should be prioritized
              for recovery action based on the predicted
              repayment probability and expected recovery
              amount.
            </p>
          </div>

        </div>

      </div>

    </div>
  )
}

export default Dashboard