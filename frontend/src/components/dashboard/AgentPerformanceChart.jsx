import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'

const data = [
  {
    name: 'Agent A',
    assigned: 120,
    recovered: 94,
  },
  {
    name: 'Agent B',
    assigned: 145,
    recovered: 110,
  },
  {
    name: 'Agent C',
    assigned: 98,
    recovered: 82,
  },
  {
    name: 'Agent D',
    assigned: 156,
    recovered: 121,
  },
  {
    name: 'Agent E',
    assigned: 112,
    recovered: 91,
  },
]

function AgentPerformanceChart() {
  return (
    <ResponsiveContainer width="100%" height={300}>
      <BarChart data={data}>
        <CartesianGrid
          strokeDasharray="3 3"
          vertical={false}
        />

        <XAxis
          dataKey="name"
          axisLine={false}
          tickLine={false}
        />

        <YAxis
          axisLine={false}
          tickLine={false}
        />

        <Tooltip />

        <Bar
          dataKey="assigned"
          name="Assigned"
          radius={[4, 4, 0, 0]}
        />

        <Bar
          dataKey="recovered"
          name="Recovered"
          radius={[4, 4, 0, 0]}
        />
      </BarChart>
    </ResponsiveContainer>
  )
}

export default AgentPerformanceChart