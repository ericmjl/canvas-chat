/**
 * Column Node Plugin (Built-in)
 *
 * Provides column nodes for extracted matrix columns.
 * Column nodes display a single column extracted from a matrix.
 * Protocol behavior comes from the shared createNodeProtocolClass factory
 * (node-protocols.js).
 */
import { NodeRegistry } from '../node-registry.js';
import { createNodeProtocolClass } from '../node-protocols.js';
import { NodeType, DEFAULT_NODE_SIZES } from '../graph-types.js';

/**
 * ColumnNode - Protocol for extracted matrix columns
 */
const ColumnNode = createNodeProtocolClass({ label: 'Column', icon: '↕️' });

// Register with NodeRegistry
NodeRegistry.register({
    type: NodeType.COLUMN,
    protocol: ColumnNode,
    defaultSize: DEFAULT_NODE_SIZES[NodeType.COLUMN],
});
