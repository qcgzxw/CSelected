const jsonServer = require('json-server')
const server = jsonServer.create()
const router = jsonServer.router('data/routers.json')
const middlewares = jsonServer.defaults()

// Set default middlewares (logger, static, cors and no-cache)
server.use(middlewares)

// Custom routes
server.get('/api/routers', (req, res) => {
  const routers = router.db.get('routers').value()
  const page = parseInt(req.query.page) || 1
  const perPage = parseInt(req.query.per_page) || 20
  const brand = req.query.brand
  const wifiGeneration = req.query.wifi_generation
  const flashable = req.query.flashable
  const cpuModel = req.query.cpu_model
  const minPrice = parseInt(req.query.min_price)
  const maxPrice = parseInt(req.query.max_price)
  const sort = req.query.sort || 'cpu_score:desc'

  // Input validation
  if (!isNaN(minPrice) && minPrice < 0) {
    return res.status(400).json({
      error: {
        code: 'INVALID_MIN_PRICE',
        message: 'min_price must be >= 0'
      }
    })
  }
  if (!isNaN(maxPrice) && maxPrice > 10000) {
    return res.status(400).json({
      error: {
        code: 'INVALID_MAX_PRICE',
        message: 'max_price must be <= 10000'
      }
    })
  }
  if (perPage < 1 || perPage > 100) {
    return res.status(400).json({
      error: {
        code: 'INVALID_PER_PAGE',
        message: 'per_page must be between 1 and 100'
      }
    })
  }

  let filtered = [...routers]

  // Apply filters
  if (brand) {
    filtered = filtered.filter(r => r.brand === brand)
  }
  if (wifiGeneration) {
    filtered = filtered.filter(r => r.wifi_generation === wifiGeneration)
  }
  if (flashable) {
    filtered = filtered.filter(r => r.flashable === flashable)
  }
  if (cpuModel) {
    filtered = filtered.filter(r => r.cpu_model && r.cpu_model.includes(cpuModel))
  }
  if (!isNaN(minPrice)) {
    filtered = filtered.filter(r => r.price_cny >= minPrice)
  }
  if (!isNaN(maxPrice)) {
    filtered = filtered.filter(r => r.price_cny <= maxPrice)
  }

  // Apply sorting
  const [sortField, sortDir] = sort.split(':')
  const allowedSortFields = ['cpu_score', 'signal_score', 'price_cny', 'id']

  if (!allowedSortFields.includes(sortField)) {
    return res.status(400).json({
      error: {
        code: 'INVALID_SORT_FIELD',
        message: `Invalid sort field. Allowed fields: ${allowedSortFields.join(', ')}`
      }
    })
  }

  filtered.sort((a, b) => {
    const aVal = a[sortField] || 0
    const bVal = b[sortField] || 0
    return sortDir === 'desc' ? bVal - aVal : aVal - bVal
  })

  // Apply pagination
  const total = filtered.length
  const start = (page - 1) * perPage
  const end = start + perPage
  const data = filtered.slice(start, end)

  res.jsonp({
    data,
    meta: {
      total,
      page,
      per_page: perPage
    }
  })
})

server.get('/api/routers/:slug', (req, res) => {
  const routers = router.db.get('routers').value()
  const routerData = routers.find(r => r.slug === req.params.slug)

  if (!routerData) {
    return res.status(404).json({
      error: {
        code: 'NOT_FOUND',
        message: '路由器不存在'
      }
    })
  }

  res.jsonp({
    data: routerData,
    meta: {
      total: 1,
      page: 1,
      per_page: 1
    }
  })
})

server.get('/api/rankings/general', (req, res) => {
  const routers = router.db.get('routers').value()
  const rankings = router.db.get('rankings.general').value() || []
  const limit = parseInt(req.query.limit) || 10

  const data = rankings
    .slice(0, limit)
    .map(id => routers.find(r => r.id === id))
    .filter(Boolean)

  res.jsonp({
    data,
    meta: {
      total: data.length,
      page: 1,
      per_page: limit
    }
  })
})

server.get('/api/rankings/cpu', (req, res) => {
  const routers = router.db.get('routers').value()
  const rankings = router.db.get('rankings.cpu').value() || []
  const limit = parseInt(req.query.limit) || 10

  const data = rankings
    .slice(0, limit)
    .map(id => routers.find(r => r.id === id))
    .filter(Boolean)

  res.jsonp({
    data,
    meta: {
      total: data.length,
      page: 1,
      per_page: limit
    }
  })
})

server.get('/api/rankings/signal', (req, res) => {
  const routers = router.db.get('routers').value()
  const rankings = router.db.get('rankings.signal').value() || []
  const limit = parseInt(req.query.limit) || 10

  const data = rankings
    .slice(0, limit)
    .map(id => routers.find(r => r.id === id))
    .filter(Boolean)

  res.jsonp({
    data,
    meta: {
      total: data.length,
      page: 1,
      per_page: limit
    }
  })
})

server.get('/api/compare', (req, res) => {
  const slugs = req.query.slugs

  if (!slugs) {
    return res.status(400).json({
      error: {
        code: 'INVALID_PARAMS',
        message: '请提供对比型号'
      }
    })
  }

  const routers = router.db.get('routers').value()
  const slugList = slugs.split(',').map(s => s.trim())

  const dataRouters = slugList
    .map(slug => routers.find(r => r.slug === slug))
    .filter(Boolean)

  if (dataRouters.length === 0) {
    return res.status(404).json({
      error: {
        code: 'NOT_FOUND',
        message: '部分型号不存在'
      }
    })
  }

  // Generate a simple conclusion
  const conclusion = `${dataRouters.length}款路由器对比数据已返回。`

  res.jsonp({
    data: {
      routers: dataRouters,
      conclusion
    },
    meta: {
      total: dataRouters.length,
      page: 1,
      per_page: dataRouters.length
    }
  })
})

server.get('/api/meta/filters', (req, res) => {
  const filters = router.db.get('filters').value()

  res.jsonp({
    data: filters,
    meta: {
      total: 5,
      page: 1,
      per_page: 5
    }
  })
})

// Use default router
server.use(router)

const PORT = 3001
server.listen(PORT, () => {
  console.log(`Mock API Server is running on http://localhost:${PORT}`)
  console.log('Available endpoints:')
  console.log(`  - GET http://localhost:${PORT}/api/routers`)
  console.log(`  - GET http://localhost:${PORT}/api/routers/:slug`)
  console.log(`  - GET http://localhost:${PORT}/api/rankings/general`)
  console.log(`  - GET http://localhost:${PORT}/api/rankings/cpu`)
  console.log(`  - GET http://localhost:${PORT}/api/rankings/signal`)
  console.log(`  - GET http://localhost:${PORT}/api/compare?slugs=...`)
  console.log(`  - GET http://localhost:${PORT}/api/meta/filters`)
})