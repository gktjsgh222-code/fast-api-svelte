<script>
    import { link, location } from 'svelte-spa-router'
    import { page, access_token, username, is_login, keyword } from '../lib/store.js'
</script>

<!-- Navigation Bar -->
 <nav class="navbar navbar-expand-lg navbar-light bg-light border-bottom">
    <div class="container-fluid">
        <a use:link class="navbar-brand fw-bold me-3" href="/" on:click={() => {$page = 0, $keyword = ''}}>JustTalk</a>
         <ul class="nav nav-pills">
            <li class="nav-item">
                <a class="nav-link {$location === '/' | $location.startsWith('/question') | $location.startsWith('/detail') ? 'active' : ''}" href="/" use:link>Q&amp;A</a>
            </li>
            <li class="nav-item">
                <a class="nav-link {$location.startsWith('/free') ? 'active' : ''}" href="/free" use:link>자유게시판</a>
            </li>
        </ul>
        <button class="navbar-toggler" 
                type="button" 
                data-bs-toggle="collapse" 
                data-bs-target="#navbarSupportedContent" 
                aria-controls="navbarSupportedContent" 
                aria-expanded="false"
                aria-label="Toggle navigation">
                <span class="navbar-toggler-icon"></span>
        </button>
        <div class="collapse navbar-collapse" id="navbarSupportedContent">
            <ul class="navbar-nav ms-auto mb-2 mb-lg-0">
                {#if $is_login}
                    <li class="nav-item">
                        <a use:link class="nav-link" href="/user-login" on:click={() => {
                            $access_token = ""
                            $username = ""
                            $is_login = false
                        }}>Logout ({$username})</a>
                    </li>
                {:else}
                    <li class="nav-item">
                        <a use:link class="nav-link" href="/user-create">Join</a>
                    </li>
                    <li class="nav-item">
                        <a use:link class="nav-link" href="/user-login">Login</a>
                    </li>
                {/if}
            </ul>
        </div>
    </div>
 </nav>