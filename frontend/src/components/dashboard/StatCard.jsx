import {
  ArrowDown,
  ArrowUp,
  Minus,
} from 'lucide-react'

function StatCard({
  title,
  value,
  description,
  trend,
  trendLabel,
  icon: Icon,
}) {
  const isPositive = trend > 0
  const isNegative = trend < 0

  return (
    <div className="rounded-xl border border-gray-200 bg-white p-5 shadow-sm">
      <div className="flex items-start justify-between">
        <div>
          <p className="text-sm font-medium text-gray-500">
            {title}
          </p>

          <h3 className="mt-2 text-2xl font-bold text-gray-900">
            {value}
          </h3>
        </div>

        {Icon && (
          <div className="rounded-lg bg-gray-100 p-3">
            <Icon size={20} className="text-gray-700" />
          </div>
        )}
      </div>

      <div className="mt-4 flex items-center gap-2">
        {trend !== undefined && (
          <span
            className={`flex items-center gap-1 text-xs font-semibold ${
              isPositive
                ? 'text-green-600'
                : isNegative
                  ? 'text-red-600'
                  : 'text-gray-500'
            }`}
          >
            {isPositive && <ArrowUp size={13} />}
            {isNegative && <ArrowDown size={13} />}
            {!isPositive && !isNegative && (
              <Minus size={13} />
            )}

            {Math.abs(trend)}%
          </span>
        )}

        {trendLabel && (
          <span className="text-xs text-gray-400">
            {trendLabel}
          </span>
        )}
      </div>

      {description && (
        <p className="mt-1 text-xs text-gray-400">
          {description}
        </p>
      )}
    </div>
  )
}

export default StatCard