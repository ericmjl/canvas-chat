/**
 * Summary Plugin (Built-in)
 *
 * Provides summary nodes for AI-generated summaries.
 * Summary nodes display concise summaries of longer content.
 * Protocol behavior comes from the shared createNodeProtocolClass factory
 * (node-protocols.js).
 */
import { NodeRegistry } from '../node-registry.js';
import { createNodeProtocolClass, Actions } from '../node-protocols.js';

/**
 * SummaryNode - Protocol for AI-generated summaries
 */
const SummaryNode = createNodeProtocolClass({
    label: 'Summary',
    icon: '📋',
    actions: [Actions.REPLY, Actions.CREATE_FLASHCARDS, Actions.COPY],
});

// Register the summary node type
NodeRegistry.register({
    type: 'summary',
    protocol: SummaryNode,
    defaultSize: { width: 640, height: 480 },
    // Note: CSS styles for summary nodes are in nodes.css (no custom CSS needed)
});

// Export SummaryNode for testing
export { SummaryNode };

console.log('Summary plugin loaded');
