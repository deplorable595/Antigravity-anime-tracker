package com.antigravity.animetracker.model;

import jakarta.persistence.*;

@Entity
@Table(name = "anime_collection")
public class Anime {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(nullable = false, length = 500)
    private String title;

    private Integer episodes;

    @Column(name = "mal_score")
    private Double malScore;

    @Column(name = "personal_rating")
    private Double personalRating;

    @Column(length = 100)
    private String status = "Plan to Watch";

    @Column(name = "image_url", length = 1000)
    private String imageUrl;

    @ManyToOne
    @JoinColumn(name = "studio_id")
    private Studio studio;

    // ── Constructors ──────────────────────────────────────

    public Anime() {
    }

    public Anime(String title, Integer episodes, Double malScore, String status, Studio studio) {
        this.title = title;
        this.episodes = episodes;
        this.malScore = malScore;
        this.status = status;
        this.studio = studio;
    }

    // ── Getters & Setters ─────────────────────────────────

    public Long getId() {
        return id;
    }

    public void setId(Long id) {
        this.id = id;
    }

    public String getTitle() {
        return title;
    }

    public void setTitle(String title) {
        this.title = title;
    }

    public Integer getEpisodes() {
        return episodes;
    }

    public void setEpisodes(Integer episodes) {
        this.episodes = episodes;
    }

    public Double getMalScore() {
        return malScore;
    }

    public void setMalScore(Double malScore) {
        this.malScore = malScore;
    }

    public Double getPersonalRating() {
        return personalRating;
    }

    public void setPersonalRating(Double personalRating) {
        this.personalRating = personalRating;
    }

    public String getStatus() {
        return status;
    }

    public void setStatus(String status) {
        this.status = status;
    }

    public Studio getStudio() {
        return studio;
    }

    public void setStudio(Studio studio) {
        this.studio = studio;
    }

    public String getImageUrl() {
        return imageUrl;
    }

    public void setImageUrl(String imageUrl) {
        this.imageUrl = imageUrl;
    }

    @Override
    public String toString() {
        return "Anime{id=" + id + ", title='" + title + "', episodes=" + episodes
                + ", malScore=" + malScore + ", status='" + status + "'}";
    }
}
