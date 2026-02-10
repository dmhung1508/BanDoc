import { defineConfig, loadEnv } from 'vite'
import path from 'path'
import react from '@vitejs/plugin-react-swc'
import tailwindcss from '@tailwindcss/vite'
import { webuiPrefix } from './src/lib/constants'

// https://vite.dev/config/
export default defineConfig(({ mode }) => {
  const env = loadEnv(mode, process.cwd(), '')

  return {
    plugins: [react(), tailwindcss()],
    resolve: {
      alias: {
        '@': path.resolve(__dirname, './src')
      },
      dedupe: ['katex']
    },
    base: webuiPrefix,
    build: {
      outDir: path.resolve(__dirname, '../lightrag/api/webui'),
      emptyOutDir: true,
      chunkSizeWarningLimit: 3800,
      rollupOptions: {
        output: {
          chunkFileNames: 'assets/[name]-[hash].js',
          entryFileNames: 'assets/[name]-[hash].js',
          assetFileNames: 'assets/[name]-[hash].[ext]'
        }
      }
    },
    server: {
      proxy:
        env.VITE_API_PROXY === 'true' && env.VITE_API_ENDPOINTS
          ? Object.fromEntries(
              env.VITE_API_ENDPOINTS.split(',').map((endpoint) => [
                endpoint,
                {
                  target: env.VITE_BACKEND_URL || 'http://localhost:9621',
                  changeOrigin: true,
                  rewrite:
                    endpoint === '/api'
                      ? (path) => path.replace(/^\/api/, '')
                      : endpoint === '/docs' ||
                        endpoint === '/redoc' ||
                        endpoint === '/openapi.json' ||
                        endpoint === '/static'
                        ? (path) => path
                        : undefined
                }
              ])
            )
          : {}
    }
  }
})
