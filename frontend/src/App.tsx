import React, { useState, useCallback } from "react";
import {
  ThemeProvider,
  createTheme,
  CssBaseline,
  Container,
  Typography,
  Box,
  CircularProgress,
  Snackbar,
  Alert,
} from "@mui/material";
import FileUpload from "./components/FileUpload";
import { ProcessResponse } from "./types";
import ResultsView from "./components/ResultsView";

const theme = createTheme({
  palette: {
    primary: {
      main: "#1976d2",
    },
    secondary: {
      main: "#dc004e",
    },
    background: {
      default: "#f5f5f5",
    },
  },
  typography: {
    h4: {
      fontWeight: 600,
      marginBottom: "1rem",
    },
  },
});

function App() {
  const [loading, setLoading] = useState(false);
  const [results, setResults] = useState<ProcessResponse | null>(null);
  const [jobId, setJobId] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  const handleDownload = useCallback(async (downloadJobId?: string) => {
    const jobToDownload = downloadJobId || jobId;
    if (!jobToDownload) return;

    try {
      // Create a hidden anchor element
      const a = document.createElement('a');
      a.href = `http://localhost:8000/download/${jobToDownload}`;
      a.download = 'updated_risk_sheet.xlsx';
      document.body.appendChild(a);
      a.click();
      
      // Clean up
      window.URL.revokeObjectURL(a.href);
      document.body.removeChild(a);
    } catch (error) {
      console.error('Error downloading file:', error);
      setError('Failed to download the file. Please try again.');
    }
  }, [jobId]);

  const handleUpload = useCallback(
    async (excelFile: File, contractFile: File) => {
      setLoading(true);
      setError(null);
      setResults(null);
      setJobId(null);

      const formData = new FormData();
      formData.append("excel_file", excelFile);
      formData.append("contract_file", contractFile);

      try {
        const response = await fetch("http://localhost:8000/process", {
          method: "POST",
          body: formData,
          headers: {
            'Accept': 'application/json',
          },
        });

        let data;
        try {
          data = await response.json();
        } catch (jsonError) {
          console.error('Failed to parse JSON response:', jsonError);
          const text = await response.text();
          console.error('Response text:', text);
          throw new Error('Failed to process the files. The server returned an invalid response.');
        }

        if (!response.ok) {
          console.error('Server error:', data);
          throw new Error(data.detail || `Server error: ${response.status} ${response.statusText}`);
        }

        if (!data.job_id) {
          console.error('No job_id in response:', data);
          throw new Error('Server did not return a job ID');
        }

        // Set the job ID for download
        setJobId(data.job_id);
        console.log('Job ID received:', data.job_id);

        // Trigger download automatically after successful processing
        try {
          // Give the server a moment to prepare the file
          await new Promise(resolve => setTimeout(resolve, 500));
          await handleDownload(data.job_id);
        } catch (downloadError) {
          console.error('Download error:', downloadError);
          // If download fails, still keep the job ID so user can try downloading manually
          throw new Error('File processed, but download failed. Please try downloading again.');
        }
      } catch (err) {
        console.error("Error in handleUpload:", err);
        setError(
          err instanceof Error ? err.message : "An unknown error occurred"
        );
      } finally {
        setLoading(false);
      }
    },
    [handleDownload]
  );

  const handleCloseSnackbar = () => {
    setError(null);
  };

  return (
    <ThemeProvider theme={theme}>
      <CssBaseline />
      <Container maxWidth="lg" sx={{ py: 4 }}>
        <Box textAlign="center" mb={4}>
          <Typography variant="h4" component="h1" gutterBottom>
            Contract Analysis Tool
          </Typography>
          <Typography variant="subtitle1" color="text.secondary">
            Upload your Excel file and contract to analyze and extract key
            information
          </Typography>
        </Box>

        <Box sx={{ mb: 6 }}>
          <FileUpload onUpload={handleUpload} disabled={loading} />
        </Box>

        {loading && (
          <Box display="flex" justifyContent="center" my={4}>
            <CircularProgress />
          </Box>
        )}

        {results && (
          <Box sx={{ mt: 4 }}>
            <ResultsView results={results} onDownload={handleDownload} />
          </Box>
        )}

        <Snackbar
          open={!!error}
          autoHideDuration={6000}
          onClose={handleCloseSnackbar}
          anchorOrigin={{ vertical: "bottom", horizontal: "center" }}
        >
          <Alert
            onClose={handleCloseSnackbar}
            severity="error"
            sx={{ width: "100%" }}
          >
            {error}
          </Alert>
        </Snackbar>
      </Container>
    </ThemeProvider>
  );
}

export default App;
