/**
 * CSV Node Plugin (Built-in)
 *
 * Provides CSV nodes for displaying CSV data with metadata.
 * CSV nodes show filename, row/column counts, column names, and
 * a markdown table preview of the data.
 */
import { Actions, analyzeDataNode, BaseNode, renderDataNodeHtml } from '../node-protocols.js';
import { NodeRegistry } from '../node-registry.js';
import { NodeType, createNode } from '../graph-types.js';
import { FileUploadHandlerPlugin } from '../file-upload-handler-plugin.js';
import { FileUploadRegistry, PRIORITY } from '../file-upload-registry.js';

/* global Papa */

/**
 * CsvNode - Protocol for CSV data display
 */
class CsvNode extends BaseNode {
    /**
     * Get the type label for this node
     * @returns {string}
     */
    getTypeLabel() {
        return 'CSV';
    }

    /**
     * Get the type icon for this node
     * @returns {string}
     */
    getTypeIcon() {
        return '📊';
    }

    /**
     * Get summary text for semantic zoom (shown when zoomed out)
     * @param {Canvas} _canvas
     * @returns {string}
     */
    getSummaryText(_canvas) {
        if (this.node.title) return this.node.title;
        const filename = this.node.filename || 'CSV Data';
        const rowCount = this.node.rowCount || '?';
        return `${filename} (${rowCount} rows)`;
    }

    /**
     * Render the content for the CSV node
     * @param {Canvas} canvas
     * @returns {string}
     */
    renderContent(canvas) {
        // Legacy CSV display fallbacks used `||` ('?' for 0 as well as missing).
        // Pre-formatting keeps that output byte-identical for any persisted value.
        const node = {
            ...this.node,
            rowCount: this.node.rowCount || '?',
            columnCount: this.node.columnCount || '?',
        };
        return renderDataNodeHtml(canvas, node, 'data.csv', null);
    }

    /**
     * Get action buttons for this node
     * @returns {Array<string>}
     */
    getActions() {
        return [Actions.ANALYZE, Actions.REPLY, Actions.SUMMARIZE, Actions.COPY];
    }

    /**
     * Handle Analyze button click - creates a Code node to analyze CSV data.
     * This is tight coupling between CSV and Code nodes (by design).
     * @param {string} nodeId - The CSV node ID
     * @param {Object} canvas - Canvas instance
     * @param {Object} graph - Graph instance
     */
    analyze(nodeId, canvas, graph) {
        analyzeDataNode(nodeId, canvas, graph, 'CSV data');
    }
}

NodeRegistry.register({
    type: 'csv',
    protocol: CsvNode,
    defaultSize: { width: 640, height: 480 },
});

// =============================================================================
// CSV File Upload Handler
// =============================================================================

/**
 * CSV File Upload Handler Plugin
 * Handles CSV file uploads and creates CSV nodes
 */
class CsvFileUploadHandler extends FileUploadHandlerPlugin {
    /**
     * Handle CSV file upload
     * @param {File} file - The CSV file to upload
     * @param {Object|null} position - Optional position for the node
     * @param {Object} _context - Additional context
     * @returns {Promise<Object>} The created CSV node
     */
    async handleUpload(file, position = null, _context = {}) {
        // Validate CSV type
        if (!file.name.endsWith('.csv') && file.type !== 'text/csv') {
            throw new Error('Please select a CSV file.');
        }

        // Validate size (10 MB limit for browser-friendly parsing)
        const MAX_SIZE = 10 * 1024 * 1024;
        this.validateFile(file, MAX_SIZE, 'CSV');

        try {
            // Read file contents
            const text = await file.text();

            // Parse CSV with Papa Parse
            const parseResult = Papa.parse(text, {
                header: true,
                skipEmptyLines: true,
                dynamicTyping: true,
            });

            if (parseResult.errors && parseResult.errors.length > 0) {
                console.warn('CSV parse warnings:', parseResult.errors);
            }

            const data = parseResult.data;
            const columns = parseResult.meta.fields || [];

            // Create preview content (first 5 rows as markdown table)
            const previewRows = data.slice(0, 5);
            let previewContent = `**${file.name}** (${data.length} rows, ${columns.length} columns)\n\n`;
            if (columns.length > 0) {
                previewContent += '| ' + columns.join(' | ') + ' |\n';
                previewContent += '| ' + columns.map(() => '---').join(' | ') + ' |\n';
                for (const row of previewRows) {
                    previewContent += '| ' + columns.map((col) => String(row[col] ?? '')).join(' | ') + ' |\n';
                }
                if (data.length > 5) {
                    previewContent += `\n*...and ${data.length - 5} more rows*`;
                }
            }

            // Create CSV node
            const nodePosition = position || this.graph.autoPosition([]);
            const csvNode = createNode(NodeType.CSV, previewContent, {
                position: nodePosition,
                title: file.name,
                filename: file.name,
                csvData: text, // Store raw CSV string for code execution
                columns: columns,
            });

            this.addNodeToCanvas(csvNode);
            this.canvas.selectNode(csvNode.id);

            this.showCanvasHint('CSV loaded! Click "Analyze" to write Python code.');

            return csvNode;
        } catch (err) {
            this.handleError(null, file, err);
            throw err;
        }
    }
}

// Register CSV file upload handler
FileUploadRegistry.register({
    id: 'csv',
    mimeTypes: ['text/csv'],
    extensions: ['.csv'],
    handler: CsvFileUploadHandler,
    priority: PRIORITY.BUILTIN,
});

export { CsvNode, CsvFileUploadHandler };
console.log('CSV node plugin loaded');
