import { useState, useEffect } from 'react'
import { useParams, Link } from 'react-router-dom'
import { ArrowLeft, FileText, CheckCircle, XCircle, AlertTriangle, Minus } from 'lucide-react'
import Layout from '../components/Layout'
import api from '../services/api'

interface AssessmentModule {
  status: string
  details: any
}

interface Assessment {
  image_quality: AssessmentModule
  ocr_extraction: AssessmentModule
  document_validation: AssessmentModule
  forensic_assessment?: AssessmentModule
  face_verification?: AssessmentModule
}

interface Document {
  id: string
  document_type: string
  status: string
  uploaded_at: string
  processed_at: string | null
  file_path: string
  assessment: Assessment | null
  extracted_data: any
}

export default function DocumentDetail() {
  const { id } = useParams<{ id: string }>()
  const [document, setDocument] = useState<Document | null>(null)
  const [loading, setLoading] = useState(true)
  const [imageUrl, setImageUrl] = useState<string | null>(null)

  useEffect(() => {
    loadDocument()
  }, [id])

  const loadDocument = async () => {
    try {
      const response = await api.get(`/api/v1/documents/${id}`)
      setDocument(response.data)
      
      // Load image
      if (response.data.file_path) {
        const imageResponse = await api.get(`/api/v1/documents/${id}/image`, {
          responseType: 'blob'
        })
        setImageUrl(URL.createObjectURL(imageResponse.data))
      }
    } catch (error) {
      console.error('Failed to load document:', error)
    } finally {
      setLoading(false)
    }
  }

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'PASSED':
        return <CheckCircle className="w-5 h-5 text-green-500" />
      case 'FAILED':
        return <XCircle className="w-5 h-5 text-red-500" />
      case 'UNCERTAIN':
        return <AlertTriangle className="w-5 h-5 text-yellow-500" />
      case 'NOT_PERFORMED':
        return <Minus className="w-5 h-5 text-gray-500" />
      default:
        return <Minus className="w-5 h-5 text-gray-500" />
    }
  }

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'PASSED':
        return 'text-green-400'
      case 'FAILED':
        return 'text-red-400'
      case 'UNCERTAIN':
        return 'text-yellow-400'
      default:
        return 'text-gray-400'
    }
  }

  if (loading) {
    return (
      <Layout>
        <div className="text-center text-gray-400 py-12">Loading document...</div>
      </Layout>
    )
  }

  if (!document) {
    return (
      <Layout>
        <div className="text-center text-gray-400 py-12">Document not found</div>
      </Layout>
    )
  }

  return (
    <Layout>
      <div className="mb-6">
        <Link to="/" className="inline-flex items-center text-indigo-400 hover:text-indigo-300">
          <ArrowLeft className="w-5 h-5 mr-2" />
          Back to Dashboard
        </Link>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Document Image */}
        <div className="bg-gray-800 rounded-lg shadow-lg p-6">
          <h2 className="text-xl font-semibold text-white mb-4">Document Image</h2>
          {imageUrl ? (
            <img
              src={imageUrl}
              alt="Document"
              className="w-full h-auto rounded border border-gray-600"
            />
          ) : (
            <div className="bg-gray-700 rounded p-12 text-center">
              <FileText className="w-16 h-16 text-gray-600 mx-auto mb-2" />
              <p className="text-gray-400">Image not available</p>
            </div>
          )}
        </div>

        {/* Document Info */}
        <div className="space-y-6">
          <div className="bg-gray-800 rounded-lg shadow-lg p-6">
            <h2 className="text-xl font-semibold text-white mb-4">Document Information</h2>
            <dl className="space-y-3">
              <div>
                <dt className="text-sm text-gray-400">Document ID</dt>
                <dd className="text-white font-mono">{document.id}</dd>
              </div>
              <div>
                <dt className="text-sm text-gray-400">Type</dt>
                <dd className="text-white">{document.document_type}</dd>
              </div>
              <div>
                <dt className="text-sm text-gray-400">Status</dt>
                <dd className="text-white">{document.status}</dd>
              </div>
              <div>
                <dt className="text-sm text-gray-400">Uploaded</dt>
                <dd className="text-white">{new Date(document.uploaded_at).toLocaleString()}</dd>
              </div>
              {document.processed_at && (
                <div>
                  <dt className="text-sm text-gray-400">Processed</dt>
                  <dd className="text-white">{new Date(document.processed_at).toLocaleString()}</dd>
                </div>
              )}
            </dl>
          </div>

          {/* Extracted Data */}
          {document.extracted_data && (
            <div className="bg-gray-800 rounded-lg shadow-lg p-6">
              <h2 className="text-xl font-semibold text-white mb-4">Extracted Information</h2>
              <dl className="space-y-3">
                {Object.entries(document.extracted_data).map(([key, value]) => (
                  <div key={key}>
                    <dt className="text-sm text-gray-400 capitalize">{key.replace(/_/g, ' ')}</dt>
                    <dd className="text-white">{String(value)}</dd>
                  </div>
                ))}
              </dl>
            </div>
          )}
        </div>
      </div>

      {/* Assessment Results */}
      {document.assessment && (
        <div className="mt-6 bg-gray-800 rounded-lg shadow-lg p-6">
          <h2 className="text-xl font-semibold text-white mb-4">Assessment Results</h2>
          <div className="space-y-4">
            {Object.entries(document.assessment).map(([module, result]) => (
              <div key={module} className="border border-gray-700 rounded-lg p-4">
                <div className="flex items-center justify-between mb-2">
                  <h3 className="text-lg font-medium text-white capitalize">
                    {module.replace(/_/g, ' ')}
                  </h3>
                  <div className="flex items-center">
                    {getStatusIcon(result.status)}
                    <span className={`ml-2 font-medium ${getStatusColor(result.status)}`}>
                      {result.status}
                    </span>
                  </div>
                </div>
                {result.details && (
                  <div className="mt-3 text-sm text-gray-300">
                    <pre className="bg-gray-900 rounded p-3 overflow-x-auto">
                      {JSON.stringify(result.details, null, 2)}
                    </pre>
                  </div>
                )}
              </div>
            ))}
          </div>
        </div>
      )}
    </Layout>
  )
}
