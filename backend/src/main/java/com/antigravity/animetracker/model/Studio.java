package com.antigravity.animetracker.model;

import jakarta.persistence.*;

@Entity
@Table(name = "studios")
public class Studio {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(nullable = false, unique = true)
    private String name;

    // ── Constructors ──────────────────────────────────────

    public Studio() {
    }

    public Studio(String name) {
        this.name = name;
    }

    // ── Getters & Setters ─────────────────────────────────

    public Long getId() {
        return id;
    }

    public void setId(Long id) {
        this.id = id;
    }

    public String getName() {
        return name;
    }

    public void setName(String name) {
        this.name = name;
    }

    @Override
    public String toString() {
        return "Studio{id=" + id + ", name='" + name + "'}";
    }
}
