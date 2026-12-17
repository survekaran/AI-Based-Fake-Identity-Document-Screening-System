import { useState, useCallback } from 'react'
import { useNavigate } from 'react-router-dom'
import { useDropzone } from 'react-dropzone'
import { Upload as UploadIcon, FileText, AlertCircle } from 'lucide-react'
import Layout from '../components/Layout'
import api from '../services/api'

export default function Upload() {
  const [file, setFile] = useState<File | null>(null)
  const [preview, setPreview] = useState<string | null>(null)
  const [uploading, setUploading] = useState(false)
  const [error, setError] = useState('')
  const navigate = useNavigate()

  const onDrop = useCallback((acceptedFiles: File[]) => {
    const file = acceptedFiles[0]
    if (file) {
      setFile(file)
      setError('')
      
      // Create preview
      const reader = new FileReader()
      reader.onloadend = () => {
        setPreview(reader.result as string)
      }
      reader.readAsDataURL(file)
    }
  }, [])

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'image/jpeg': ['.jpg', '.jpeg'],
      'image/png': ['.png'],
    },
    maxFiles: 1,
    maxSize: 10 * 1024 * 1024, // 10MB
  })

  const handleUpload = async () => {
    if (!file) return

    setUploading(true)
    setError('')

    try {
      const formData = new FormData()
      formData.append('file', file)
      formData.append('document_type', 'PASSPORT')

      const response = await api.post('/api/v1/documents/upload', formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      })

      navigate(`/documents/${response.data.id}`)
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Upload failed. Please try again.')
    } finally {
      setUploading(false)
    }
  }

  return (
    <Layout>
      <div className="max-w-4xl mx-auto">
        <h1 className="text-3xl font-bold text-white mb-8">Upload Passport</h1>

        <div className="bg-gray-800 rounded-lg shadow-lg p-6 mb-6">
          <div
            {...getRootProps()}
            className={`border-2 border-dashed rounded-lg p-12 text-center cursor-pointer transition-colors ${
              isDragActive
                ? 'border-indigo-500 bg-indigo-900 bg-opacity-20'
                : 'border-gray-600 hover:border-gray-500'
            }`}
          >
            <input {...getInputProps()} />
            <UploadIcon className="w-16 h-16 text-gray-400 mx-auto mb-4" />
            {isDragActive ? (
              <p className="text-white text-lg">Drop the passport image here...</p>
            ) : (
              <>
                <p className="text-white text-lg mb-2">
                  Drag and drop a passport image here, or click to select
                </p>
                <p className="text-gray-400 text-sm">
                  Supported formats: JPG, PNG (max 10MB)
                </p>
              </>
            )}
          </div>
        </div>

        {preview && (
          <div className="bg-gray-800 rounded-lg shadow-lg p-6 mb-6">
            <h2 className="text-xl font-semibold text-white mb-4">Preview</h2>
            <div className="flex items-start space-x-6">
              <img
                src={preview}
                alt="Preview"
                className="w-96 h-auto rounded border border-gray-600"
              />
              <div className="flex-1">
                <div className="flex items-center text-gray-300 mb-4">
                  <FileText className="w-5 h-5 mr-2" />
                  <div>
                    <p className="font-medium">{file?.name}</p>
                    <p className="text-sm text-gray-400">
                      {file && (file.size / 1024 / 1024).toFixed(2)} MB
                    </p>
                  </div>
                </div>

                {error && (
                  <div className="flex items-start bg-red-900 bg-opacity-50 border border-red-700 rounded p-4 mb-4">
                    <AlertCircle className="w-5 h-5 text-red-400 mr-2 flex-shrink-0 mt-0.5" />
                    <p className="text-sm text-red-200">{error}</p>
                  </div>
                )}

                <div className="space-y-3">
                  <button
                    onClick={handleUpload}
                    disabled={uploading}
                    className="w-full bg-indigo-600 hover:bg-indigo-700 text-white font-medium py-2 px-4 rounded disabled:opacity-50 disabled:cursor-not-allowed"
                  >
                    {uploading ? 'Processing...' : 'Process Document'}
                  </button>
                  <button
                    onClick={() => {
                      setFile(null)
                      setPreview(null)
                      setError('')
                    }}
                    className="w-full bg-gray-700 hover:bg-gray-600 text-white font-medium py-2 px-4 rounded"
                  >
                    Clear
                  </button>
                </div>
              </div>
            </div>
          </div>
        )}

        <div className="bg-gray-800 rounded-lg shadow-lg p-6">
          <h2 className="text-xl font-semibold text-white mb-4">Guidelines</h2>
          <ul className="list-disc list-inside text-gray-300 space-y-2">
            <li>Upload a clear, well-lit image of the passport data page</li>
            <li>Ensure all text is readable and in focus</li>
            <li>Avoid glare, shadows, or obstructions</li>
            <li>Minimum recommended resolution: 300 DPI</li>
            <li>The system will extract information from the Machine Readable Zone (MRZ)</li>
          </ul>
        </div>
      </div>
    </Layout>
  )
}
