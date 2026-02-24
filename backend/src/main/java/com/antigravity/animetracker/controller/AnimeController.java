package com.antigravity.animetracker.controller;

import com.antigravity.animetracker.model.Anime;
import com.antigravity.animetracker.model.Studio;
import com.antigravity.animetracker.repository.AnimeRepository;
import com.antigravity.animetracker.repository.StudioRepository;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.List;

@RestController
@RequestMapping("/api/anime")
public class AnimeController {

    private final AnimeRepository animeRepository;
    private final StudioRepository studioRepository;

    public AnimeController(AnimeRepository animeRepository, StudioRepository studioRepository) {
        this.animeRepository = animeRepository;
        this.studioRepository = studioRepository;
    }

    /**
     * GET /api/anime — Retrieve the full list of anime.
     */
    @GetMapping
    public ResponseEntity<List<Anime>> getAllAnime() {
        List<Anime> animeList = animeRepository.findAll();
        return ResponseEntity.ok(animeList);
    }

    /**
     * POST /api/anime/add — Save a new anime object to the database.
     *
     * If the incoming JSON contains a studio with a name that already exists,
     * the existing studio record is reused instead of creating a duplicate.
     */
    @PostMapping("/add")
    public ResponseEntity<Anime> addAnime(@RequestBody Anime anime) {
        // Resolve studio: reuse existing or save new
        if (anime.getStudio() != null && anime.getStudio().getName() != null) {
            String studioName = anime.getStudio().getName().trim();
            Studio studio = studioRepository
                    .findByName(studioName)
                    .orElseGet(() -> studioRepository.save(new Studio(studioName)));
            anime.setStudio(studio);
        }

        Anime saved = animeRepository.save(anime);
        return ResponseEntity.status(HttpStatus.CREATED).body(saved);
    }
}
