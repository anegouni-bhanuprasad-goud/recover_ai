import {
  Cell,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
} from 'recharts'

const data = [
  {
    name: 'Low Risk',
    value: 48,
  },
  {
    name: 'Medium Risk',
    value: 32,
  },
  {
    name: 'High Risk',
    value: 20,
  },
]

function RiskDistributionChart() {
  return (
    <div className="flex flex-col items-center">
      <ResponsiveContainer width="100%" height={260}>
        <PieChart>
          <Pie
            data={data}
            dataKey="value"
            nameKey="name"
            cx="50%"
            cy="50%"
            innerRadius={65}
            outerRadius={95}
            paddingAngle={3}
          >
            {data.map((entry) => (
              <Cell key={entry.name} />
            ))}
          </Pie>

          <Tooltip
            formatter={(value) => [`${value}%`]}
          />
        </PieChart>
      </ResponsiveContainer>

      <div className="grid w-full grid-cols-3 gap-2">
        {data.map((item) => (
          <div
            key={item.name}
            className="text-center"
          >
            <p className="text-lg font-bold text-gray-900">
              {item.value}%
            </p>

            <p className="text-xs text-gray-500">
              {item.name}
            </p>
          </div>
        ))}
      </div>
    </div>
  )
}

export default RiskDistributionChart