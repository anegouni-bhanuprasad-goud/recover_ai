import {
  Area,
  AreaChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'

const data = [
  {
    month: 'Jan',
    recovered: 4200000,
    target: 5000000,
  },
  {
    month: 'Feb',
    recovered: 4700000,
    target: 5200000,
  },
  {
    month: 'Mar',
    recovered: 5100000,
    target: 5500000,
  },
  {
    month: 'Apr',
    recovered: 5800000,
    target: 5600000,
  },
  {
    month: 'May',
    recovered: 6200000,
    target: 6000000,
  },
  {
    month: 'Jun',
    recovered: 6800000,
    target: 6500000,
  },
]

function formatAmount(value) {
  return `₹${(value / 100000).toFixed(0)}L`
}

function RecoveryTrendChart() {
  return (
    <ResponsiveContainer width="100%" height={300}>
      <AreaChart data={data}>
        <CartesianGrid
          strokeDasharray="3 3"
          vertical={false}
        />

        <XAxis
          dataKey="month"
          axisLine={false}
          tickLine={false}
        />

        <YAxis
          axisLine={false}
          tickLine={false}
          tickFormatter={formatAmount}
        />

        <Tooltip
          formatter={(value) => [
            `₹${Number(value).toLocaleString('en-IN')}`,
          ]}
        />

        <Area
          type="monotone"
          dataKey="target"
          strokeWidth={2}
          fillOpacity={0.05}
        />

        <Area
          type="monotone"
          dataKey="recovered"
          strokeWidth={2}
          fillOpacity={0.15}
        />
      </AreaChart>
    </ResponsiveContainer>
  )
}

export default RecoveryTrendChart