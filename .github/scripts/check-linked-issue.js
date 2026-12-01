'use strict';

const query = `
  query($owner: String!, $name: String!, $number: Int!) {
    repository(owner: $owner, name: $name) {
      pullRequest(number: $number) {
        body
        closingIssuesReferences(first: 100) {
          nodes { number repository { nameWithOwner } }
          pageInfo { hasNextPage }
        }
      }
    }
  }
`;

function visibleText(body) {
  const withoutComments = body.replace(/<!--[\s\S]*?(?:-->|$)/g, '');
  const lines = [];
  let fence = null;

  for (const line of withoutComments.split('\n')) {
    const marker = line.match(/^ {0,3}(`{3,}|~{3,})/);
    if (fence) {
      if (marker && marker[1][0] === fence[0] && marker[1].length >= fence.length &&
          line.slice(marker[0].length).trim() === '') {
        fence = null;
      }
      continue;
    }
    if (marker) {
      fence = marker[1];
      continue;
    }
    lines.push(line.replace(/(`+)(.*?)\1/g, ''));
  }
  return lines.join('\n');
}

function hasClosingReference(body, linkedIssues, repository) {
  const linked = new Set(linkedIssues.map(issue =>
    `${issue.repository.nameWithOwner.toLowerCase()}#${issue.number}`
  ));
  const reference = /\b(?:close[sd]?|fix(?:e[sd])?|resolve[sd]?)[ \t]*:?[ \t]+(?:(?<repo>[\w.-]+\/[\w.-]+))?#(?<number>[1-9]\d*)(?![\w])/gi;

  for (const match of visibleText(body).matchAll(reference)) {
    const repo = (match.groups.repo || repository).toLowerCase();
    if (linked.has(`${repo}#${match.groups.number}`)) {
      return true;
    }
  }
  return false;
}

async function checkPullRequest(env, request = fetch) {
  const [owner, name, extra] = (env.GITHUB_REPOSITORY || '').split('/');
  const number = Number(env.PR_NUMBER);
  if (!owner || !name || extra || !Number.isSafeInteger(number) || number < 1 ||
      !env.GH_TOKEN || !env.GITHUB_GRAPHQL_URL) {
    throw new Error('Missing or invalid GitHub repository, pull request number, token, or API URL.');
  }

  const response = await request(env.GITHUB_GRAPHQL_URL, {
    method: 'POST',
    headers: {
      authorization: `Bearer ${env.GH_TOKEN}`,
      'content-type': 'application/json',
    },
    body: JSON.stringify({ query, variables: { owner, name, number } }),
  });
  if (!response.ok) {
    throw new Error(`GitHub API request failed with HTTP ${response.status}.`);
  }
  const result = await response.json();
  if (result.errors) {
    throw new Error(`GitHub API error: ${result.errors.map(error => error.message).join('; ')}`);
  }
  const pr = result.data?.repository?.pullRequest;
  if (!pr || !pr.closingIssuesReferences || pr.closingIssuesReferences.pageInfo.hasNextPage) {
    throw new Error('Could not retrieve all linked issues for the pull request.');
  }
  return hasClosingReference(pr.body, pr.closingIssuesReferences.nodes, `${owner}/${name}`);
}

if (require.main === module) {
  checkPullRequest(process.env).then(valid => {
    if (!valid) {
      throw new Error(
        'Add a valid closing reference, such as "Fixes #123", to the pull request description.'
      );
    }
    console.log('The pull request description contains a linked issue.');
  }).catch(error => {
    console.error(`::error::${error.message}`);
    process.exitCode = 1;
  });
}

module.exports = { checkPullRequest, hasClosingReference };
