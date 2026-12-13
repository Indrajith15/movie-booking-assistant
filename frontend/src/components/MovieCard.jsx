import './MovieCard.css'
function MovieCard({ title, genre, rating, year, language, poster, description, onSelect }) {
    return (
        <div className="movie-card">
            <img src={poster} alt={title} />
            <h2>{title}</h2>
            <p>{genre}</p>
            <p>Rating: {rating}</p>
            <p>Year: {year}</p>
            <p>Language: {language}</p>

            <p>{description}</p>

            <button onClick={onSelect}>View Details</button>
        </div>
    )
}

export default MovieCard;


