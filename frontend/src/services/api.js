// Configuración base para las llamadas a la API de MLB
const API_BASE_URL = 'http://localhost:8000/api';

// Función auxiliar para construir URLs
const buildUrl = (endpoint, params = {}) => {
    const url = new URL(`${API_BASE_URL}/${endpoint}`);
    Object.entries(params).forEach(([key, value]) => {
        if (value !== undefined && value !== null) {
            url.searchParams.append(key, value);
        }
    });
    return url.toString();
};

// Función auxiliar para realizar peticiones
const fetchApi = async (url, options = {}) => {
    try {
        const response = await fetch(url, {
            ...options,
            headers: {
                'Content-Type': 'application/json',
                ...options.headers,
            },
        });

        if (!response.ok) {
            throw new Error(`Error HTTP: ${response.status}`);
        }

        return await response.json();
    } catch (error) {
        console.error('Error en la petición:', error);
        throw error;
    }
};

// Endpoints de la API
export const mlbApi = {
    // Deportes
    getSports: () => fetchApi(buildUrl('sports')),
    getSportById: (sportId) => fetchApi(buildUrl(`sports/${sportId}`)),

    // Ligas
    getLeagues: (params) => fetchApi(buildUrl('leagues', params)),
    getLeagueById: (leagueId) => fetchApi(buildUrl(`leagues/${leagueId}`)),

    // Divisiones
    getDivisions: (params) => fetchApi(buildUrl('divisions', params)),
    getDivisionById: (divisionId) => fetchApi(buildUrl(`divisions/${divisionId}`)),

    // Equipos
    getTeams: (params) => fetchApi(buildUrl('teams', params)),
    getTeamById: (teamId) => fetchApi(buildUrl(`teams/${teamId}`)),

    // Jugadores
    getPlayers: (params) => fetchApi(buildUrl('people', params)),
    getPlayerById: (playerId) => fetchApi(buildUrl(`people/${playerId}`)),

    // Juegos
    getGames: (params) => fetchApi(buildUrl('games', params)),
    getGameById: (gamePk) => fetchApi(buildUrl(`game/${gamePk}/feed/live`)),
    getGameBoxscore: (gamePk) => fetchApi(buildUrl(`game/${gamePk}/boxscore`)),
    getGameLinescore: (gamePk) => fetchApi(buildUrl(`game/${gamePk}/linescore`)),
    getGamePlayByPlay: (gamePk) => fetchApi(buildUrl(`game/${gamePk}/playByPlay`)),
    getGameContextMetrics: (gamePk) => fetchApi(buildUrl(`game/${gamePk}/contextMetrics`)),
    getGameWinProbability: (gamePk) => fetchApi(buildUrl(`game/${gamePk}/winProbability`)),

    // Estadísticas
    getStats: (params) => fetchApi(buildUrl('stats', params)),
    getTeamStats: (teamId, params) => fetchApi(buildUrl(`teams/${teamId}/stats`, params)),
    getPlayerStats: (playerId, params) => fetchApi(buildUrl(`people/${playerId}/stats`, params)),

    // Posiciones
    getStandings: (params) => fetchApi(buildUrl('standings', params)),

    // Premios
    getAwards: (params) => fetchApi(buildUrl('awards', params)),
    getAwardById: (awardId) => fetchApi(buildUrl(`awards/${awardId}`)),
    getAwardRecipients: (awardId) => fetchApi(buildUrl(`awards/${awardId}/recipients`)),

    // Draft
    getDraft: (year) => fetchApi(buildUrl(`draft/${year}`)),
    getDraftProspects: (year) => fetchApi(buildUrl(`draft/prospects/${year}`)),
    getDraftLatest: (year) => fetchApi(buildUrl(`draft/${year}/latest`)),

    // Home Run Derby
    getHomeRunDerby: (gamePk) => fetchApi(buildUrl(`homeRunDerby/${gamePk}`)),
    getHomeRunDerbyBracket: (gamePk) => fetchApi(buildUrl(`homeRunDerby/${gamePk}/bracket`)),
    getHomeRunDerbyPool: (gamePk) => fetchApi(buildUrl(`homeRunDerby/${gamePk}/pool`)),

    // Asistencia
    getAttendance: (params) => fetchApi(buildUrl('attendance', params)),

    // Conferencias
    getConferences: (params) => fetchApi(buildUrl('conferences', params)),
    getConferenceById: (conferenceId) => fetchApi(buildUrl(`conferences/${conferenceId}`)),

    // Ritmo de Juego
    getGamePace: (params) => fetchApi(buildUrl('gamePace', params)),

    // High/Low
    getHighLow: (orgType, params) => fetchApi(buildUrl(`highLow/${orgType}`, params)),

    // All-Star
    getAllStarBallot: (leagueId, season) => fetchApi(buildUrl(`league/${leagueId}/allStarBallot`, { season })),
    getAllStarWriteIns: (leagueId, season) => fetchApi(buildUrl(`league/${leagueId}/allStarWriteIns`, { season })),
    getAllStarFinalVote: (leagueId, season) => fetchApi(buildUrl(`league/${leagueId}/allStarFinalVote`, { season })),
};