import { saveAs } from 'file-saver';
import * as XLSX from 'xlsx';
import { jsPDF } from 'jspdf';
import 'jspdf-autotable';

/**
 * Service for exporting data in various formats (CSV, Excel, PDF)
 */
class ExportService {
  /**
   * Export data as CSV file
   * @param {Array} data - Array of objects to export
   * @param {string} filename - Name of the file without extension
   */
  exportToCSV(data, filename = 'export') {
    if (!data || !data.length) {
      console.error('No data to export');
      return;
    }

    try {
      // Convert data to CSV format
      const headers = Object.keys(data[0]);
      const csvContent = [
        headers.join(','), // Header row
        ...data.map(row => 
          headers.map(header => {
            // Handle values that need quotes (contains comma, newline, or quotes)
            const value = row[header] === null || row[header] === undefined ? '' : row[header];
            const stringValue = String(value);
            return stringValue.includes(',') || stringValue.includes('\n') || stringValue.includes('"') 
              ? `"${stringValue.replace(/"/g, '""')}"` 
              : stringValue;
          }).join(',')
        )
      ].join('\n');

      // Create blob and save file
      const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' });
      saveAs(blob, `${filename}.csv`);
      
      return true;
    } catch (error) {
      console.error('Error exporting to CSV:', error);
      return false;
    }
  }

  /**
   * Export data as Excel file
   * @param {Array} data - Array of objects to export
   * @param {string} filename - Name of the file without extension
   * @param {string} sheetName - Name of the sheet in Excel file
   */
  exportToExcel(data, filename = 'export', sheetName = 'Sheet1') {
    if (!data || !data.length) {
      console.error('No data to export');
      return;
    }

    try {
      // Create workbook and worksheet
      const workbook = XLSX.utils.book_new();
      const worksheet = XLSX.utils.json_to_sheet(data);
      
      // Add worksheet to workbook
      XLSX.utils.book_append_sheet(workbook, worksheet, sheetName);
      
      // Generate Excel file and save
      const excelBuffer = XLSX.write(workbook, { bookType: 'xlsx', type: 'array' });
      const blob = new Blob([excelBuffer], { type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' });
      saveAs(blob, `${filename}.xlsx`);
      
      return true;
    } catch (error) {
      console.error('Error exporting to Excel:', error);
      return false;
    }
  }

  /**
   * Export data as PDF file
   * @param {Array} data - Array of objects to export
   * @param {string} filename - Name of the file without extension
   * @param {string} title - Title to display at the top of the PDF
   * @param {Object} options - Additional options for PDF generation
   */
  exportToPDF(data, filename = 'export', title = 'Data Export', options = {}) {
    if (!data || !data.length) {
      console.error('No data to export');
      return;
    }

    try {
      // Create new PDF document
      const doc = new jsPDF(options.orientation || 'portrait', 'pt');
      
      // Add title
      doc.setFontSize(18);
      doc.text(title, 40, 40);
      
      // Add timestamp
      const timestamp = new Date().toLocaleString();
      doc.setFontSize(10);
      doc.text(`Generated: ${timestamp}`, 40, 60);
      
      // Extract headers and rows for the table
      const headers = Object.keys(data[0]);
      const rows = data.map(row => headers.map(header => row[header]));
      
      // Generate the table
      doc.autoTable({
        head: [headers],
        body: rows,
        startY: 70,
        margin: { top: 80 },
        styles: { overflow: 'linebreak' },
        headStyles: { fillColor: [66, 66, 66] },
        ...options.tableOptions
      });
      
      // Save the PDF
      doc.save(`${filename}.pdf`);
      
      return true;
    } catch (error) {
      console.error('Error exporting to PDF:', error);
      return false;
    }
  }

  /**
   * Export chart as image
   * @param {Object} chartRef - Reference to the chart component
   * @param {string} filename - Name of the file without extension
   * @param {string} format - Image format (png or jpeg)
   */
  exportChartAsImage(chartRef, filename = 'chart', format = 'png') {
    if (!chartRef || !chartRef.current) {
      console.error('No chart reference provided');
      return;
    }

    try {
      // Get chart canvas and convert to image
      const canvas = chartRef.current.canvas;
      const imageData = canvas.toDataURL(`image/${format}`);
      
      // Create download link
      const link = document.createElement('a');
      link.download = `${filename}.${format}`;
      link.href = imageData;
      link.click();
      
      return true;
    } catch (error) {
      console.error('Error exporting chart as image:', error);
      return false;
    }
  }

  /**
   * Format data for export (clean up data, format dates, etc.)
   * @param {Array} data - Raw data to format
   * @param {Object} options - Formatting options
   * @returns {Array} - Formatted data
   */
  formatDataForExport(data, options = {}) {
    if (!data || !data.length) return [];
    
    return data.map(item => {
      const formattedItem = { ...item };
      
      // Format dates if specified
      if (options.dateFields && options.dateFields.length) {
        options.dateFields.forEach(field => {
          if (formattedItem[field]) {
            formattedItem[field] = new Date(formattedItem[field]).toLocaleDateString();
          }
        });
      }
      
      // Format currency if specified
      if (options.currencyFields && options.currencyFields.length) {
        options.currencyFields.forEach(field => {
          if (formattedItem[field] !== undefined && formattedItem[field] !== null) {
            formattedItem[field] = new Intl.NumberFormat('en-US', { 
              style: 'currency', 
              currency: 'USD' 
            }).format(formattedItem[field]);
          }
        });
      }
      
      // Remove specified fields
      if (options.excludeFields && options.excludeFields.length) {
        options.excludeFields.forEach(field => {
          delete formattedItem[field];
        });
      }
      
      // Rename fields if specified
      if (options.renameFields && Object.keys(options.renameFields).length) {
        Object.keys(options.renameFields).forEach(oldName => {
          if (formattedItem[oldName] !== undefined) {
            formattedItem[options.renameFields[oldName]] = formattedItem[oldName];
            delete formattedItem[oldName];
          }
        });
      }
      
      return formattedItem;
    });
  }
}

export default new ExportService();
