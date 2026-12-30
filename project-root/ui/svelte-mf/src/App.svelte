<script>
  import { onMount } from "svelte";

  const apiUrl = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";

  let loading = true;
  let error = "";
  let candidates = [];
  let highlightedSkills = [];

  async function loadCandidates() {
    loading = true;
    error = "";

    try {
      const response = await fetch(`${apiUrl}/candidates/`);
      if (!response.ok) {
        throw new Error("No fue posible cargar los candidatos");
      }

      candidates = await response.json();
      const skillBag = candidates
        .flatMap((candidate) => (candidate.skills || "").split(","))
        .map((skill) => skill.trim())
        .filter(Boolean);

      const counts = skillBag.reduce((acc, skill) => {
        // "python" y "Python" son la misma habilidad
        const key = skill.toLowerCase();
        acc[key] = [skill, (acc[key]?.[1] || 0) + 1];
        return acc;
      }, {});

      highlightedSkills = Object.values(counts)
        .sort((a, b) => b[1] - a[1])
        .slice(0, 8);
    } catch (err) {
      error = err.message;
    } finally {
      loading = false;
    }
  }

  onMount(loadCandidates);
</script>

<svelte:head>
  <title>Resumen de candidatos</title>
</svelte:head>

<main>
  {#if error}
    <section class="block error" role="alert">{error}</section>
  {:else}
    <div class="grid">
      <section class="block blue">
        <strong>{candidates.length}</strong>
        <span>{candidates.length === 1 ? "candidato registrado" : "candidatos registrados"}</span>
      </section>
      <section class="block lime">
        <strong>{candidates.filter((c) => c.experience).length}</strong>
        <span>con años de experiencia registrados</span>
      </section>

      <section class="block white">
        <h2>Habilidades más frecuentes</h2>
        {#if highlightedSkills.length}
          <ul>
            {#each highlightedSkills as [skill, count]}
              <li>
                <div class="row"><span>{skill}</span><b>{count}</b></div>
                <div class="bar"><i style:width="{(count / highlightedSkills[0][1]) * 100}%"></i></div>
              </li>
            {/each}
          </ul>
        {:else}
          <p>Todavía no hay habilidades registradas.</p>
        {/if}
      </section>

      <section class="block white">
        <h2>Últimos en llegar</h2>
        {#if candidates.length}
          <ul>
            {#each [...candidates].sort((a, b) => b.id - a.id).slice(0, 5) as candidate}
              <li>
                <b>{candidate.name}</b>
                <p>{candidate.skills || "Sin habilidades detectadas"}</p>
              </li>
            {/each}
          </ul>
        {:else}
          <p>Todavía no hay candidatos.</p>
        {/if}
      </section>
    </div>
  {/if}

  <button on:click={loadCandidates} disabled={loading}>
    {loading ? "Actualizando..." : "Actualizar datos"}
  </button>
</main>

<style>
  :global(body) {
    margin: 0;
    background: #e9eef9;
    color: #11162b;
    font: 400 1rem/1.5 "Instrument Sans Variable", system-ui, sans-serif;
  }
  .grid { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }
  .block { min-width: 0; padding: 26px; border-radius: 28px; }
  .blue { background: #2340ff; color: #fff; }
  .lime { background: #d4f53c; }
  .white { background: #fff; }
  .error { background: #ffe0d8; color: #6b1a08; }
  strong, h2 { font-family: "Bricolage Grotesque Variable", system-ui, sans-serif; }
  strong { display: block; font-size: 5rem; font-weight: 800; line-height: 0.95; letter-spacing: -0.05em; }
  .block > span { font-size: 1.1rem; font-weight: 600; }
  h2 { margin: 0 0 18px; font-size: 1.5rem; font-weight: 750; letter-spacing: -0.02em; }
  ul { display: grid; gap: 14px; margin: 0; padding: 0; list-style: none; }
  p { margin: 2px 0 0; color: #505873; display: -webkit-box; -webkit-box-orient: vertical; -webkit-line-clamp: 2; line-clamp: 2; overflow: hidden; }
  .row { display: flex; justify-content: space-between; gap: 12px; font-weight: 600; }
  .bar { height: 10px; margin-top: 5px; border-radius: 5px; background: #e4eafb; }
  .bar i { display: block; height: 100%; border-radius: 5px; background: #ff6a45; }
  button { margin-top: 16px; padding: 12px 20px; border: 0; border-radius: 14px; background: #11162b; color: #fff; font: inherit; font-weight: 650; cursor: pointer; }
  button:hover { background: #2340ff; }
  button:focus-visible { outline: 3px solid #ff6a45; outline-offset: 2px; }
  @media (max-width: 640px) { .grid { grid-template-columns: 1fr; } }
</style>
