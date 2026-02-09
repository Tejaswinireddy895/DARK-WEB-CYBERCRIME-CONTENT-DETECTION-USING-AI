/**
 * ============================================
 * FIR GENERATION DIALOG
 * Simple form to generate FIR and show case reference
 * ============================================
 */

import { useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import {
  X,
  FileText,
  AlertCircle,
  CheckCircle,
  Loader2,
  Download,
  Copy,
  Eye
} from 'lucide-react'
import GlowCard from './GlowCard'

export default function FIRDialog({ isOpen, onClose, analysisResult }) {
  const [step, setStep] = useState('form') // 'form' or 'success'
  const [formData, setFormData] = useState({ name: '', email: '', phone: '' })
  const [isLoading, setIsLoading] = useState(false)
  const [error, setError] = useState(null)
  const [firResponse, setFirResponse] = useState(null)

  const handleGenerateFIR = async (e) => {
    e.preventDefault()
    if (!formData.name || (!formData.email && !formData.phone)) {
      setError('Please enter name and email or phone')
      return
    }

    setIsLoading(true)
    setError(null)

    try {
      const response = await fetch('/api/fir/generate', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          analysis_data: analysisResult,
          name: formData.name,
          email: formData.email,
          phone: formData.phone,
          notification_method: formData.email && formData.phone ? 'both' : (formData.email ? 'email' : 'sms')
        })
      })

      if (!response.ok) {
        const err = await response.json()
        throw new Error(err.detail || 'Failed to generate FIR')
      }

      const data = await response.json()
      setFirResponse(data)
      setStep('success')
    } catch (err) {
      setError(err.message)
    } finally {
      setIsLoading(false)
    }
  }

  const handleDownloadPDF = async () => {
    try {
      const response = await fetch(`/api/fir/download/${firResponse.fir_id}`)
      if (!response.ok) throw new Error('Download failed')
      const blob = await response.blob()
      const url = window.URL.createObjectURL(blob)
      const link = document.createElement('a')
      link.href = url
      link.download = `FIR-${firResponse.fir_id}.pdf`
      link.click()
      window.URL.revokeObjectURL(url)
    } catch (err) {
      setError(err.message)
    }
  }

  const handleViewPDF = () => {
    try {
      // Open PDF in new tab for viewing (inline display)
      if (firResponse.case_ref) {
        window.open(`/api/fir/view/${firResponse.case_ref}`, '_blank', 'width=1000,height=800')
      } else {
        setError('Case reference not available for viewing')
      }
    } catch (err) {
      setError(err.message)
    }
  }

  const handleReset = () => {
    setStep('form')
    setFormData({ name: '', email: '', phone: '' })
    setError(null)
    setFirResponse(null)
    onClose()
  }

  if (!isOpen) return null

  return (
    <AnimatePresence>
      {isOpen && (
        <div className="fixed inset-0 z-50 flex items-center justify-center">
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            onClick={onClose}
            className="absolute inset-0 bg-black/60 backdrop-blur-sm"
          />

          <motion.div
            initial={{ opacity: 0, scale: 0.95, y: 20 }}
            animate={{ opacity: 1, scale: 1, y: 0 }}
            exit={{ opacity: 0, scale: 0.95, y: 20 }}
            className="relative w-full max-w-md mx-4"
          >
            <GlowCard className="p-6">
              <div className="flex items-center justify-between mb-6">
                <div className="flex items-center gap-2">
                  <FileText className="w-5 h-5 text-cyber-500" />
                  <h2 className="text-lg font-bold text-white">Generate FIR</h2>
                </div>
                <button
                  onClick={onClose}
                  className="p-2 hover:bg-dark-500/50 rounded-lg transition-colors"
                >
                  <X className="w-5 h-5 text-text-secondary" />
                </button>
              </div>

              <AnimatePresence mode="wait">
                {step === 'form' && (
                  <motion.form
                    key="form"
                    initial={{ opacity: 0, x: 20 }}
                    animate={{ opacity: 1, x: 0 }}
                    exit={{ opacity: 0, x: -20 }}
                    onSubmit={handleGenerateFIR}
                    className="space-y-4"
                  >
                    <div>
                      <label className="block text-sm text-text-secondary mb-1">
                        Full Name *
                      </label>
                      <input
                        type="text"
                        value={formData.name}
                        onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                        placeholder="John Doe"
                        className="w-full px-3 py-2 rounded-lg bg-dark-500 border border-cyber/20 
                                 text-white placeholder-text-muted focus:border-cyber-500 
                                 focus:outline-none transition-colors"
                        required
                      />
                    </div>

                    <div>
                      <label className="block text-sm text-text-secondary mb-1">
                        Email Address
                      </label>
                      <input
                        type="email"
                        value={formData.email}
                        onChange={(e) => setFormData({ ...formData, email: e.target.value })}
                        placeholder="john@example.com"
                        className="w-full px-3 py-2 rounded-lg bg-dark-500 border border-cyber/20 
                                 text-white placeholder-text-muted focus:border-cyber-500 
                                 focus:outline-none transition-colors"
                      />
                    </div>

                    <div>
                      <label className="block text-sm text-text-secondary mb-1">
                        Phone Number
                      </label>
                      <input
                        type="tel"
                        value={formData.phone}
                        onChange={(e) => setFormData({ ...formData, phone: e.target.value })}
                        placeholder="+91 98765 43210"
                        className="w-full px-3 py-2 rounded-lg bg-dark-500 border border-cyber/20 
                                 text-white placeholder-text-muted focus:border-cyber-500 
                                 focus:outline-none transition-colors"
                      />
                    </div>

                    {error && (
                      <div className="p-3 rounded-lg bg-risk-critical/10 border border-risk-critical/30 
                                    flex items-center gap-2">
                        <AlertCircle className="w-4 h-4 text-risk-critical" />
                        <span className="text-sm text-risk-critical">{error}</span>
                      </div>
                    )}

                    <button
                      type="submit"
                      disabled={isLoading}
                      className="w-full py-2.5 rounded-lg bg-gradient-to-r from-cyber-500 to-cyber-600 
                               text-dark-500 font-semibold flex items-center justify-center gap-2
                               hover:shadow-glow disabled:opacity-50 disabled:cursor-not-allowed
                               transition-all"
                    >
                      {isLoading ? (
                        <>
                          <Loader2 className="w-4 h-4 animate-spin" />
                          Generating...
                        </>
                      ) : (
                        <>
                          <FileText className="w-4 h-4" />
                          Generate FIR
                        </>
                      )}
                    </button>
                  </motion.form>
                )}

                {step === 'success' && firResponse && (
                  <motion.div
                    key="success"
                    initial={{ opacity: 0, scale: 0.9 }}
                    animate={{ opacity: 1, scale: 1 }}
                    exit={{ opacity: 0, scale: 0.9 }}
                    className="space-y-4"
                  >
                    <div className="flex justify-center mb-4">
                      <div className="w-12 h-12 rounded-full bg-risk-low/20 border-2 border-risk-low 
                                    flex items-center justify-center">
                        <CheckCircle className="w-6 h-6 text-risk-low" />
                      </div>
                    </div>

                    <div className="text-center">
                      <h3 className="text-base font-bold text-white mb-1">FIR Generated!</h3>
                      <p className="text-sm text-text-muted">Your report is ready to download</p>
                    </div>

                    <div className="p-3 rounded-lg bg-dark-500/50 border border-cyber/10">
                      <p className="text-xs text-text-muted mb-1">FIR ID</p>
                      <div className="flex items-center gap-2">
                        <span className="text-white font-mono text-sm flex-1">{firResponse.fir_id}</span>
                        <button
                          onClick={() => navigator.clipboard.writeText(firResponse.fir_id)}
                          className="p-1.5 hover:bg-cyber-500/20 rounded transition-colors"
                        >
                          <Copy className="w-4 h-4 text-cyber-500" />
                        </button>
                      </div>
                    </div>

                    {firResponse.case_ref && (
                      <div className="p-3 rounded-lg bg-cyber-500/10 border border-cyber-500/30">
                        <p className="text-xs text-text-muted mb-1">Case Reference</p>
                        <div className="flex items-center gap-2">
                          <span className="text-white font-mono text-sm flex-1">{firResponse.case_ref}</span>
                          <button
                            onClick={() => navigator.clipboard.writeText(firResponse.case_ref)}
                            className="p-1.5 hover:bg-cyber-500/20 rounded transition-colors"
                          >
                            <Copy className="w-4 h-4 text-cyber-500" />
                          </button>
                        </div>
                      </div>
                    )}

                    <div className="flex gap-2">
                      <button
                        onClick={handleViewPDF}
                        className="flex-1 py-2.5 rounded-lg bg-gradient-to-r from-risk-low to-risk-low/80 
                                 text-white font-semibold flex items-center justify-center gap-2
                                 hover:shadow-glow transition-all"
                      >
                        <Eye className="w-4 h-4" />
                        View PDF
                      </button>
                      <button
                        onClick={handleDownloadPDF}
                        className="flex-1 py-2.5 rounded-lg bg-gradient-to-r from-cyber-500 to-cyber-600 
                                 text-dark-500 font-semibold flex items-center justify-center gap-2
                                 hover:shadow-glow transition-all"
                      >
                        <Download className="w-4 h-4" />
                        Download PDF
                      </button>
                    </div>

                    <button
                      onClick={handleReset}
                      className="w-full py-2.5 rounded-lg border border-cyber/20 text-cyber-500 
                               font-semibold hover:border-cyber-500 hover:bg-cyber-500/10
                               transition-all"
                    >
                      Close
                    </button>
                  </motion.div>
                )}
              </AnimatePresence>
            </GlowCard>
          </motion.div>
        </div>
      )}
    </AnimatePresence>
  )
}
