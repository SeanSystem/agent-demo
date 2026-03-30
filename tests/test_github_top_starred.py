import unittest
from unittest.mock import patch, MagicMock
from github_top_starred import get_top_starred_repos

class TestGitHubTopStarred(unittest.TestCase):
    @patch('github_top_starred.requests.get')
    def test_get_top_starred_repos_success(self, mock_get):
        # Mocking a successful response from GitHub API
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            'items': [
                {'full_name': 'repo1', 'stargazers_count': 100},
                {'full_name': 'repo2', 'stargazers_count': 50}
            ]
        }
        mock_get.return_value = mock_response

        repos = get_top_starred_repos('python', limit=2)
        
        self.assertEqual(len(repos), 2)
        self.assertEqual(repos[0]['full_name'], 'repo1')
        self.assertEqual(repos[1]['stargazers_count'], 50)
        mock_get.assert_called_once_with(
            "https://api.github.com/search/repositories",
            params={"q": "language:python", "sort": "stars", "order": "desc", "per_page": 2}
        )

    @patch('github_top_starred.requests.get')
    def test_get_top_starred_repos_failure(self, mock_get):
        # Mocking a failed response from GitHub API
        mock_response = MagicMock()
        mock_response.status_code = 404
        mock_response.raise_for_status.side_effect = Exception("Not Found")
        mock_get.return_value = mock_response

        with self.assertRaises(Exception) as context:
            get_top_starred_repos('nonexistent_lang')
        
        self.assertTrue("Not Found" in str(context.exception))

if __name__ == '__main__':
    unittest.main()
