'use strict';

const assert = require('node:assert/strict');
const test = require('node:test');
const { checkPullRequest, hasClosingReference } = require('../.github/scripts/check-linked-issue');

const repository = 'colinmakerofthings/PixelBrain32';
const issues = [
  { number: 26, repository: { nameWithOwner: repository } },
  { number: 42, repository: { nameWithOwner: 'example/other' } },
];

test('accepts a GitHub-linked issue with a closing keyword in the description', () => {
  assert.equal(hasClosingReference('Fixes: #26', issues, repository), true);
  assert.equal(hasClosingReference('resolves example/other#42', issues, repository), true);
});

test('rejects mentions, sidebar-only links and references to unlinked issues', () => {
  assert.equal(hasClosingReference('See #26', issues, repository), false);
  assert.equal(hasClosingReference('Fixes #27', issues, repository), false);
  assert.equal(hasClosingReference('Fixes #26', [], repository), false);
});

test('does not count references in comments or code', () => {
  assert.equal(hasClosingReference('<!-- Fixes #26 -->', issues, repository), false);
  assert.equal(hasClosingReference('`Fixes #26`', issues, repository), false);
  assert.equal(hasClosingReference('```md\nFixes #26\n```', issues, repository), false);
});

test('queries GitHub and checks its linked-issue response', async () => {
  const env = {
    GITHUB_REPOSITORY: repository,
    PR_NUMBER: '27',
    GH_TOKEN: 'test-token',
    GITHUB_GRAPHQL_URL: 'https://example.invalid/graphql',
  };
  const request = async (url, options) => {
    assert.equal(url, env.GITHUB_GRAPHQL_URL);
    assert.deepEqual(JSON.parse(options.body).variables, {
      owner: 'colinmakerofthings',
      name: 'PixelBrain32',
      number: 27,
    });
    return {
      ok: true,
      json: async () => ({
        data: { repository: { pullRequest: {
          body: 'Closes #26',
          closingIssuesReferences: { nodes: issues, pageInfo: { hasNextPage: false } },
        } } },
      }),
    };
  };
  assert.equal(await checkPullRequest(env, request), true);
});

test('reports GitHub API errors rather than treating them as valid links', async () => {
  const env = {
    GITHUB_REPOSITORY: repository,
    PR_NUMBER: '27',
    GH_TOKEN: 'test-token',
    GITHUB_GRAPHQL_URL: 'https://example.invalid/graphql',
  };
  await assert.rejects(
    checkPullRequest(env, async () => ({ ok: false, status: 403 })),
    /HTTP 403/
  );
});
