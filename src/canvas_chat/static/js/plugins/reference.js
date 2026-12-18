/**
 * Reference Plugin (Built-in)
 *
 * Provides reference nodes for search results and web links.
 * Reference nodes display title, URL, and snippet from search results.
 * They support fetching full content and summarizing via the FETCH_SUMMARIZE
 * action. Protocol behavior comes from the shared createNodeProtocolClass
 * factory (node-protocols.js).
 */
import { NodeRegistry } from '../node-registry.js';
import { createNodeProtocolClass, Actions } from '../node-protocols.js';

/**
 * ReferenceNode - Protocol for search results
 */
const ReferenceNode = createNodeProtocolClass({
    label: 'Reference',
    icon: '🔗',
    actions: [Actions.REPLY, Actions.FETCH_SUMMARIZE, Actions.COPY],
});

NodeRegistry.register({
    type: 'reference',
    protocol: ReferenceNode,
    defaultSize: { width: 420, height: 200 },
});

export { ReferenceNode };
console.log('Reference plugin loaded');
