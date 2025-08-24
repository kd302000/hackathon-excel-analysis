import React, { useCallback, useState } from 'react';
import { useDropzone } from 'react-dropzone';
import { Button, Typography, Paper, Box, Alert } from '@mui/material';
import { Upload as UploadIcon, Description as DescriptionIcon } from '@mui/icons-material';

interface FileUploadProps {
  onUpload: (excelFile: File, contractFile: File) => void;
  disabled?: boolean;
}

const FileUpload: React.FC<FileUploadProps> = ({ onUpload, disabled = false }) => {
  const [excelFile, setExcelFile] = useState<File | null>(null);
  const [contractFile, setContractFile] = useState<File | null>(null);
  const [error, setError] = useState<string | null>(null);

  const onDropExcel = useCallback((acceptedFiles: File[]) => {
    const file = acceptedFiles[0];
    if (file.name.endsWith('.xlsx') || file.name.endsWith('.xls')) {
      setExcelFile(file);
      setError(null);
    } else {
      setError('Please upload a valid Excel file (.xlsx or .xls)');
    }
  }, []);

  const onDropContract = useCallback((acceptedFiles: File[]) => {
    const file = acceptedFiles[0];
    if (file.name.endsWith('.pdf') || file.name.endsWith('.docx') || file.name.endsWith('.doc')) {
      setContractFile(file);
      setError(null);
    } else {
      setError('Please upload a valid contract file (.pdf, .docx, or .doc)');
    }
  }, []);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!excelFile || !contractFile) {
      setError('Please upload both Excel and contract files');
      return;
    }
    onUpload(excelFile, contractFile);
  };

  const { getRootProps: getExcelRootProps, getInputProps: getExcelInputProps } = useDropzone({
    onDrop: onDropExcel,
    accept: {
      'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet': ['.xlsx'],
      'application/vnd.ms-excel': ['.xls']
    },
    maxFiles: 1,
    disabled: disabled
  });

  const { getRootProps: getContractRootProps, getInputProps: getContractInputProps } = useDropzone({
    onDrop: onDropContract,
    accept: {
      'application/pdf': ['.pdf'],
      'application/vnd.openxmlformats-officedocument.wordprocessingml.document': ['.docx'],
      'application/msword': ['.doc']
    },
    maxFiles: 1,
    disabled: disabled
  });

  return (
    <Paper variant="outlined" sx={{ p: 3, backgroundColor: 'background.paper' }}>
      <Typography variant="h6" gutterBottom>
        Upload Files
      </Typography>
      
      <Box sx={{ mb: 3 }}>
        <Typography variant="subtitle2" gutterBottom>
          Excel File (XLSX/XLS)
        </Typography>
        <Paper
          variant="outlined"
          {...getExcelRootProps()}
          sx={{
            p: 3,
            border: '2px dashed',
            borderColor: 'divider',
            textAlign: 'center',
            cursor: disabled ? 'not-allowed' : 'pointer',
            backgroundColor: 'action.hover',
            '&:hover': {
              borderColor: 'primary.main',
              backgroundColor: 'action.selected',
            },
          }}
        >
          <input {...getExcelInputProps()} />
          <UploadIcon color="action" sx={{ fontSize: 48, mb: 1 }} />
          <Typography>
            {excelFile ? excelFile.name : 'Drag & drop your Excel file here, or click to select'}
          </Typography>
          <Typography variant="caption" color="text.secondary">
            Supports .xlsx, .xls
          </Typography>
        </Paper>
      </Box>

      <Box sx={{ mb: 3 }}>
        <Typography variant="subtitle2" gutterBottom>
          Contract File (PDF/DOCX/DOC)
        </Typography>
        <Paper
          variant="outlined"
          {...getContractRootProps()}
          sx={{
            p: 3,
            border: '2px dashed',
            borderColor: 'divider',
            textAlign: 'center',
            cursor: disabled ? 'not-allowed' : 'pointer',
            backgroundColor: 'action.hover',
            '&:hover': {
              borderColor: 'primary.main',
              backgroundColor: 'action.selected',
            },
          }}
        >
          <input {...getContractInputProps()} />
          <DescriptionIcon color="action" sx={{ fontSize: 48, mb: 1 }} />
          <Typography>
            {contractFile ? contractFile.name : 'Drag & drop your contract file here, or click to select'}
          </Typography>
          <Typography variant="caption" color="text.secondary">
            Supports .pdf, .docx, .doc
          </Typography>
        </Paper>
      </Box>

      {error && (
        <Alert severity="error" sx={{ mb: 2 }}>
          {error}
        </Alert>
      )}

      <Button
        variant="contained"
        color="primary"
        onClick={handleSubmit}
        disabled={!excelFile || !contractFile || disabled}
        fullWidth
        size="large"
      >
        Process Files
      </Button>
    </Paper>
  );
};

export default FileUpload;
