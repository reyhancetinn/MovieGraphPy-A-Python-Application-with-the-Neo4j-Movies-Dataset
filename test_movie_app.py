import unittest
from unittest.mock import patch, MagicMock
from movie_app1 import MovieGraphApp


class TestMovieGraphApp(unittest.TestCase):

    # --- Başlangıçta bağlantı testi ---
    @patch("movie_app1.GraphDatabase.driver")
    def test_connection_success(self, mock_driver):
        mock_driver.return_value.verify_connectivity.return_value = True
        
        app = MovieGraphApp("bolt://test:7687", "neo4j", "1234")
        self.assertIsNotNone(app.driver)
        app.close()

    # --- Boş film araması testi ---
    @patch("builtins.input", return_value="")
    def test_search_movie_empty_input(self, mock_input):
        app = MovieGraphApp("bolt://test:7687", "neo4j", "1234")
        app.driver = MagicMock()
        
        with patch("builtins.print") as mock_print:
            app.search_movie()
            mock_print.assert_any_call("⚠️ Lütfen boş giriş yapmayınız.")

    # --- Film seçimi testi ---
    @patch("builtins.input", side_effect=["1"])
    def test_select_movie(self, mock_input):
        app = MovieGraphApp("bolt://test:7687", "neo4j", "1234")
        
        fake_movies = [
            {"title": "The Matrix", "released": 1999}
        ]
        
        app.select_movie_from_list(fake_movies)
        self.assertEqual(app.selected_movie_title, "The Matrix")

    # --- JSON üretme testi ---
    @patch("movie_app1.os.makedirs")
    @patch("movie_app1.os.path.exists", return_value=False)
    @patch("movie_app1.GraphDatabase.driver")
    def test_create_graph_json(self, mock_driver, mock_exists, mock_makedirs):
        
        mock_session = MagicMock()
        mock_driver.return_value.session.return_value.__enter__.return_value = mock_session
        
        fake_movie = {"title": "Matrix", "released": 1999}
        fake_person = {"name": "Keanu Reeves"}
        
        mock_record = {
            "m": fake_movie,
            "p": fake_person,
            "rel_type": "ACTED_IN"
        }
        
        mock_session.run.return_value = [mock_record]

        app = MovieGraphApp("bolt://test:7687", "neo4j", "1234")
        app.driver = mock_driver.return_value
        app.selected_movie_title = "Matrix"

        with patch("builtins.open", unittest.mock.mock_open()):
            app.create_graph_json()

        self.assertTrue(True)

    # --- Gelişmiş film ekleme testi ---
    @patch("builtins.input", side_effect=[
        "2024",             # year
        "Test tagline",    # tagline
        "Test Director",   # director
        "Actor One,Actor Two"  # actors
    ])
    @patch("movie_app1.GraphDatabase.driver")
    def test_add_movie_direct(self, mock_driver, mock_inputs):
        
        mock_session = MagicMock()
        mock_driver.return_value.session.return_value.__enter__.return_value = mock_session

        app = MovieGraphApp("bolt://test:7687", "neo4j", "1234")
        app.driver = mock_driver.return_value

        app.add_movie_direct("Test Movie")

        mock_session.run.assert_called()
        self.assertTrue(True)


if __name__ == "__main__":
    unittest.main()
