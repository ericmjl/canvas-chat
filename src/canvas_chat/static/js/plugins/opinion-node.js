/**
 * Opinion Node Plugin (Built-in)
 *
 * Provides opinion nodes for committee member opinions.
 * Opinion nodes represent individual committee member's opinions in the
 * committee feature. They support stop/continue controls for streaming
 * responses and include actions for summarizing and creating flashcards.
 * Protocol behavior comes from the shared createNodeProtocolClass factory
 * (node-protocols.js).
 */
import { NodeRegistry } from '../node-registry.js';
import { createNodeProtocolClass, STREAMING_RESPONSE_SPEC } from '../node-protocols.js';

/**
 * OpinionNode - Protocol for committee member opinions
 */
const OpinionNode = createNodeProtocolClass({
    label: 'Opinion',
    icon: '🗣️',
    ...STREAMING_RESPONSE_SPEC,
});

NodeRegistry.register({
    type: 'opinion',
    protocol: OpinionNode,
    defaultSize: { width: 640, height: 480 },
});

export { OpinionNode };
console.log('Opinion node plugin loaded');
