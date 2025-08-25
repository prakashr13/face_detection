import React, { useState, useRef, useCallback } from 'react';
import './App.css';

interface ImageData {
  id: number;
  file: File | null;
  previewUrl: string | null;
  imageType: string;
  uploadStatus: 'idle' | 'uploading' | 'success' | 'error';
  base64Data?: string;
}

interface VerificationResult {
  status: string;
  is_verified: boolean;
  is_valid_id: boolean;
  is_valid_selfie: boolean;
  confidence: string;
  details: {
    id_check: string;
    selfie_check: string;
    match_check: string;
  };
  error?: string;
}

const API_BASE_URL = 'http://127.0.0.1:8888';

const App: React.FC = () => {
  const [images, setImages] = useState<ImageData[]>([
    { id: 1, file: null, previewUrl: null, imageType: 'id_card', uploadStatus: 'idle' },
    { id: 2, file: null, previewUrl: null, imageType: 'selfie', uploadStatus: 'idle' }
  ]);
  
  const [verificationResult, setVerificationResult] = useState<VerificationResult | null>(null);
  const [isVerifying, setIsVerifying] = useState(false);
  
  const fileInputRefs = useRef<(HTMLInputElement | null)[]>([]);

  const handleVerify = useCallback(async () => {
    // Check if both files are selected
    const idCard = images.find(img => img.imageType === 'id_card' && img.base64Data);
    const selfie = images.find(img => img.imageType === 'selfie' && img.base64Data);

    if (!idCard || !selfie) {
      alert('Please select both ID card and selfie images before verifying.');
      return;
    }

    setIsVerifying(true);
    setVerificationResult(null);

    try {
      const payload = {
        id_image: idCard.base64Data,
        id_image_type: "base64",
        selfie_image: selfie.base64Data,
        selfie_image_type: "base64"
      };

      console.log('Sending verification request with base64 data');

      const response = await fetch(`${API_BASE_URL}/match_id_selfie`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(payload),
      });

      if (!response.ok) {
        const errorData = await response.json().catch(() => ({}));
        throw new Error(errorData.message || `Verification failed: ${response.statusText}`);
      }

      const result: VerificationResult = await response.json();
      setVerificationResult(result);
      
      console.log('Verification result:', result);

    } catch (error) {
      console.error('Verification error:', error);
      setVerificationResult({
        status: 'error',
        is_verified: false,
        is_valid_id: false,
        is_valid_selfie: false,
        confidence: 'Error',
        details: {
          id_check: 'Error',
          selfie_check: 'Error',
          match_check: 'Error'
        },
        error: error instanceof Error ? error.message : 'Unknown error'
      });
    } finally {
      setIsVerifying(false);
    }
  }, [images]);

  const handleFileChange = useCallback((id: number, e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      const file = e.target.files[0];
      
      if (!file.type.match('image.*')) {
        alert('Please select an image file (JPEG, PNG, GIF, etc.)');
        return;
      }
      
      const reader = new FileReader();
      reader.onload = (e) => {
        const previewUrl = e.target?.result as string;
        
        // Store both preview URL and base64 data
        const base64Data = previewUrl;
        
        setImages(prev => prev.map(img => 
          img.id === id ? { 
            ...img, 
            file, 
            previewUrl, 
            base64Data,
            uploadStatus: 'success' 
          } : img
        ));
      };
      
      reader.readAsDataURL(file);
    }
  }, []);

  const handleReset = useCallback((id: number) => {
    setImages(prev => prev.map(img => 
      img.id === id ? { 
        ...img, 
        file: null, 
        previewUrl: null, 
        base64Data: undefined,
        uploadStatus: 'idle' 
      } : img
    ));
    
    // Reset the file input
    if (fileInputRefs.current[id]) {
      fileInputRefs.current[id]!.value = '';
    }
  }, []);

  const handleBoxClick = useCallback((id: number) => {
    fileInputRefs.current[id]?.click();
  }, []);

  const handleDragOver = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    e.currentTarget.classList.add('dragover');
  }, []);

  const handleDragLeave = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    e.currentTarget.classList.remove('dragover');
  }, []);

  const handleDrop = useCallback((id: number, e: React.DragEvent) => {
    e.preventDefault();
    e.currentTarget.classList.remove('dragover');
    
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      const file = e.dataTransfer.files[0];
      
      if (!file.type.match('image.*')) {
        alert('Please drop an image file (JPEG, PNG, GIF, etc.)');
        return;
      }
      
      const reader = new FileReader();
      reader.onload = (e) => {
        const previewUrl = e.target?.result as string;
        
        // Store both preview URL and base64 data
        const base64Data = previewUrl;
        
        setImages(prev => prev.map(img => 
          img.id === id ? { 
            ...img, 
            file, 
            previewUrl, 
            base64Data,
            uploadStatus: 'success' 
          } : img
        ));
      };
      
      reader.readAsDataURL(file);
    }
  }, []);

  const getStatusText = (status: ImageData['uploadStatus']) => {
    switch (status) {
      case 'uploading': return 'Uploading...';
      case 'success': return 'Ready ✓';
      case 'error': return 'Error!';
      default: return '';
    }
  };

  const getStatusClass = (status: ImageData['uploadStatus']) => {
    switch (status) {
      case 'uploading': return 'status-uploading';
      case 'success': return 'status-success';
      case 'error': return 'status-error';
      default: return '';
    }
  };

  const areBothImagesReady = images.every(img => 
    img.uploadStatus === 'success' || img.imageType === 'other'
  );

  return (
    <div className="app">
      <div className="container">
        <h1>Face Detection & Verification</h1>
        <p className="subtitle">Upload ID card and selfie for face matching</p>
        
        <div className="upload-container">
          {images.map((image) => (
            <div 
              key={image.id}
              className="upload-box"
              onClick={() => handleBoxClick(image.id)}
              onDragOver={handleDragOver}
              onDragLeave={handleDragLeave}
              onDrop={(e) => handleDrop(image.id, e)}
            >
              <input
                type="file"
                ref={el => fileInputRefs.current[image.id] = el}
                onChange={(e) => handleFileChange(image.id, e)}
                accept="image/*"
                className="file-input"
              />
              
              {image.previewUrl ? (
                <div className="preview-container">
                  <img 
                    src={image.previewUrl} 
                    alt="Preview" 
                    className="preview-image" 
                  />
                  <div className={`upload-status ${getStatusClass(image.uploadStatus)}`}>
                    {getStatusText(image.uploadStatus)}
                  </div>
                  <button 
                    className="reset-btn"
                    onClick={(e) => {
                      e.stopPropagation();
                      handleReset(image.id);
                    }}
                  >
                    ×
                  </button>
                </div>
              ) : (
                <div className="upload-area">
                  <div className="upload-icon">📁</div>
                  <p className="upload-text">Click to upload {image.imageType.replace('_', ' ')}</p>
                  <p className="upload-subtext">or drag and drop</p>
                </div>
              )}
            </div>
          ))}
        </div>

        {/* Verify Button */}
        <div className="verify-section">
          <button 
            className={`verify-btn ${areBothImagesReady ? '' : 'disabled'}`}
            onClick={handleVerify}
            disabled={!areBothImagesReady || isVerifying}
          >
            {isVerifying ? 'Verifying...' : 'Verify Face Match'}
          </button>
        </div>

        {/* Verification Result */}
        {verificationResult && (
          <div className={`verification-result ${verificationResult.is_verified ? 'success' : 'error'}`}>
            <h3>Verification Result</h3>
            <div className="result-card">
              <div className="result-header">
                <span className="result-status">
                  {verificationResult.is_verified ? '✅ VERIFIED' : '❌ NOT VERIFIED'}
                </span>
                <span className="confidence">
                  Confidence: {verificationResult.confidence}
                </span>
              </div>
              
              <div className="result-details">
                <div className="detail-item">
                  <strong>ID Check:</strong> {verificationResult.details.id_check}
                </div>
                <div className="detail-item">
                  <strong>Selfie Check:</strong> {verificationResult.details.selfie_check}
                </div>
                <div className="detail-item">
                  <strong>Match Check:</strong> {verificationResult.details.match_check}
                </div>
              </div>

              {verificationResult.error && (
                <div className="error-message">
                  <strong>Error:</strong> {verificationResult.error}
                </div>
              )}
            </div>
          </div>
        )}

        {/* File Info Display */}
        <div className="upload-info">
          {images.map(image => (
            image.uploadStatus === 'success' && image.file && (
              <div key={image.id} className="info-card">
                <h4>{image.imageType.replace('_', ' ').toUpperCase()} Ready</h4>
                <p><strong>Filename:</strong> {image.file.name}</p>
                <p><strong>Size:</strong> {(image.file.size / 1024).toFixed(2)} KB</p>
                <p><strong>Type:</strong> {image.file.type}</p>
                <p><strong>Format:</strong> Base64 (direct upload)</p>
              </div>
            )
          ))}
        </div>
        
        <div className="instructions">
          <h3>How to use:</h3>
          <ul>
            <li>Select an ID card image (left box) and a selfie (right box)</li>
            <li>Images are converted to base64 format locally</li>
            <li>Click "Verify Face Match" to send base64 data directly to server</li>
            <li>No file uploads needed - faster verification</li>
            <li>Supported formats: JPG, PNG, GIF, WEBP</li>
          </ul>
        </div>
        
        <div className="footer">
          <p>Connect to: {API_BASE_URL}</p>
        </div>
      </div>
    </div>
  );
};

export default App;