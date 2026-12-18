/**
 * Review Node Plugin (Built-in)
 *
 * Provides review nodes for committee member reviews of other opinions.
 * Review nodes represent a committee member's review of other members'
 * opinions. They support stop/continue controls for streaming responses
 * and include actions for summarizing and creating flashcards. Protocol
 * behavior comes from the shared createNodeProtocolClass factory
 * (node-protocols.js).
 */
import { NodeRegistry } from '../node-registry.js';
import { createNodeProtocolClass, STREAMING_RESPONSE_SPEC } from '../node-protocols.js';

/**
 * ReviewNode - Protocol for committee member reviews
 */
const ReviewNode = createNodeProtocolClass({
    label: 'Review',
    icon: '🔍',
    ...STREAMING_RESPONSE_SPEC,
});

NodeRegistry.register({
    type: 'review',
    protocol: ReviewNode,
    defaultSize: { width: 640, height: 480 },
});

export { ReviewNode };
console.log('Review node plugin loaded');
