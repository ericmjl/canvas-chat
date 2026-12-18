/**
 * Row Node Plugin (Built-in)
 *
 * Provides row nodes for extracted matrix rows.
 * Row nodes display a single row extracted from a matrix.
 * Protocol behavior comes from the shared createNodeProtocolClass factory
 * (node-protocols.js).
 */
import { NodeRegistry } from '../node-registry.js';
import { createNodeProtocolClass } from '../node-protocols.js';
import { NodeType, DEFAULT_NODE_SIZES } from '../graph-types.js';

/**
 * RowNode - Protocol for extracted matrix rows
 */
const RowNode = createNodeProtocolClass({ label: 'Row', icon: '↔️' });

// Register with NodeRegistry
NodeRegistry.register({
    type: NodeType.ROW,
    protocol: RowNode,
    defaultSize: DEFAULT_NODE_SIZES[NodeType.ROW],
});
