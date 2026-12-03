import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'
import { fileURLToPath } from 'node:url'

const faceDetectionCommonJsEntry = fileURLToPath(
  new URL('./node_modules/@tensorflow-models/face-detection/dist/index.js', import.meta.url),
)

const faceLandmarksDetectionCommonJsEntry = fileURLToPath(
  new URL('./node_modules/@tensorflow-models/face-landmarks-detection/dist/index.js', import.meta.url),
)

// https://vite.dev/config/
export default defineConfig({
  plugins: [react()],
  resolve: {
    alias: [
      {
        find: /^@tensorflow-models\/face-detection$/,
        replacement: faceDetectionCommonJsEntry,
      },
      {
        find: /^@tensorflow-models\/face-landmarks-detection$/,
        replacement: faceLandmarksDetectionCommonJsEntry,
      },
    ],
  },
})
