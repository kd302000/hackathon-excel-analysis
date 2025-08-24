import React from 'react';
import { Paper, Typography, Box, Button, Accordion, AccordionSummary, AccordionDetails, Divider, Chip } from '@mui/material';
import ExpandMoreIcon from '@mui/icons-material/ExpandMore';
import DownloadIcon from '@mui/icons-material/Download';
import { ProcessResponse } from '../types';

interface ResultsViewProps {
  results: ProcessResponse;
  onDownload: () => void;
}

const ResultsView: React.FC<ResultsViewProps> = ({ results, onDownload }) => {
  return (
    <Paper variant="outlined" sx={{ p: 3, backgroundColor: 'background.paper' }}>
      <Box display="flex" justifyContent="space-between" alignItems="center" mb={3}>
        <Typography variant="h6">Analysis Results</Typography>
        <Button
          variant="contained"
          color="primary"
          startIcon={<DownloadIcon />}
          onClick={onDownload}
          size="large"
        >
          Download Excel
        </Button>
      </Box>

      <Box mb={3}>
        <Typography variant="subtitle2" color="text.secondary" gutterBottom>
          Processed {results.results.length} rows
        </Typography>
      </Box>

      <Box sx={{ maxHeight: '60vh', overflowY: 'auto', pr: 1 }}>
        {results.results.map((result, index) => (
          <Accordion key={index} defaultExpanded={index === 0} sx={{ mb: 2 }}>
            <AccordionSummary expandIcon={<ExpandMoreIcon />}>
              <Box width="100%" display="flex" alignItems="center">
                <Typography sx={{ width: '30%', flexShrink: 0 }}>Row {result.row_index}</Typography>
                <Typography noWrap sx={{ color: 'text.secondary' }}>
                  {result.area_of_review || 'No area specified'}
                </Typography>
                {result.clause_numbers && (
                  <Chip 
                    label={`Clause ${result.clause_numbers}`} 
                    size="small" 
                    sx={{ ml: 'auto', mr: 1 }} 
                  />
                )}
              </Box>
            </AccordionSummary>
            <AccordionDetails>
              <Box mb={2}>
                <Typography variant="subtitle2" gutterBottom>Particulars:</Typography>
                <Typography variant="body2" sx={{ whiteSpace: 'pre-line', mb: 2 }}>
                  {result.particulars || 'No particulars provided'}
                </Typography>
              </Box>

              <Box mb={2}>
                <Typography variant="subtitle2" gutterBottom>Suggested Revision:</Typography>
                <Typography variant="body2" sx={{ whiteSpace: 'pre-line', mb: 2, color: 'primary.main' }}>
                  {result.suggested_revision || 'No revision suggested'}
                </Typography>
              </Box>

              {result.hits && result.hits.length > 0 && (
                <Box>
                  <Typography variant="subtitle2" gutterBottom>Relevant Sections:</Typography>
                  {result.hits.map((hit, hitIndex) => (
                    <Paper 
                      key={hitIndex} 
                      variant="outlined" 
                      sx={{ 
                        p: 2, 
                        mb: 2, 
                        backgroundColor: 'background.default',
                        borderLeft: '4px solid',
                        borderLeftColor: 'primary.main'
                      }}
                    >
                      <Box display="flex" justifyContent="space-between" mb={1}>
                        <Typography variant="caption" color="text.secondary">
                          {hit.page ? `Page ${hit.page}` : 'No page number'}
                        </Typography>
                        <Chip 
                          label={`Score: ${hit.score.toFixed(2)}`} 
                          size="small" 
                          color="primary"
                          variant="outlined"
                        />
                      </Box>
                      <Typography variant="body2">
                        {hit.text}
                      </Typography>
                    </Paper>
                  ))}
                </Box>
              )}
            </AccordionDetails>
            {index < results.results.length - 1 && <Divider />}
          </Accordion>
        ))}
      </Box>
    </Paper>
  );
};

export default ResultsView;
