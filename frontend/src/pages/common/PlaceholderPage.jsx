function PlaceholderPage({ title, description }) {
  return (
    <div>
      <h1 className="text-2xl font-bold text-gray-900">
        {title}
      </h1>

      <p className="mt-1 text-sm text-gray-500">
        {description || 'This page is available. Content will be added here.'}
      </p>
    </div>
  )
}

export default PlaceholderPage
