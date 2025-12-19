<script>
    import fastapi from "../lib/api";
    import { link } from 'svelte-spa-router'
    import { page, is_login, keyword, q_search_type as search_type } from "../lib/store";
    import moment from "moment/min/moment-with-locales";
    moment.locale('ko')

    let question_list = []
    let size = 10
    let total = 0
    let kw = ''

    $: total_page = Math.ceil(total/size)

    function get_question_list() {
        let params = {
            page : $page,
            size : size,
            keyword : $keyword,
            search_type : $search_type,
        }

        fastapi('get', '/api/question/list', params, (json) => {
            question_list = json.question_list
            total = json.total
            kw = $keyword
        })
    }

    $:$page, $keyword, $search_type, get_question_list()
</script>

<div class="container my-3">
    <div class="row my-3">
        <div class="col-6">
            <a use:link href="/question-create" class="btn btn-primary {$is_login ? '' : 'disabled'}">작성하기</a>
        </div>
        <div class="col-6">
            <div class="input-group search-box">
                <select class="form-select search-select" bind:value={$search_type}>
                    <option value="all">전체</option>
                    <option value="subject">제목</option>
                    <option value="content">내용</option>
                    <option value="answer">답변</option>
                    <option value="username">작성자</option>
                </select>
                <input type="text" class="form-control serach-input" bind:value={kw}>
                <button class="btn btn-outline-secondary search-btn" on:click={() => {$keyword = kw, $page = 0}}>검색</button>
            </div>
        </div>
    </div>
    <table class="table">
        <thead>
            <tr class="text-center table-dark">
                <th>No</th>
                <th style="width: 50%;">제목</th>
                <th>작성자</th>
                <th>작성일시</th>
                <th>조회수</th>
            </tr>
        </thead>
        <tbody>
            {#each question_list as question, i}
            <tr class="text-center">
                <td>{total - ($page * size) - i}</td>
                <td class="text-start">
                    <a use:link href="/detail/{question.id}">{question.subject}</a>
                    {#if question.answers.length > 0}
                    <span class="text-danger small mx-2">({question.answers.length})</span>
                    {/if}
                </td>
                <td>{question.user ? question.user.username : ""}</td>
                <td>{moment(question.create_date).format("YYYY년 MM월 DD일 a hh:mm")}</td>
                <td>{question.view_count}</td>
            </tr>
            {/each}
        </tbody>
    </table>
    <!-- paging -->
     <ul class="pagination justify-content-center">
        <!-- Fisrt page -->
         <li class="page-item {$page === 0 && 'disabled'}">
            <button class="page-link" on:click="{() => $page = 0}">◀◀</button>
         </li>
        <!-- Previous page -->
         <li class="page-item {$page <= 0 && 'disabled'}">
            <button class="page-link" on:click="{() => $page--}">◀</button>
        </li>
        <!-- page number -->     
         {#each Array(total_page) as _, loop_page}
         {#if loop_page >= $page - 3 && loop_page <= $page + 3}
         <li class="page-item {loop_page === $page && 'active'}">
            <button class="page-link" on:click="{() => $page = loop_page}">{loop_page + 1}</button>
         </li>
         {/if}
         {/each}
        <!-- Next page -->
         <li class="page-item {$page >= total_page - 1 && 'disabled'}">
            <button class="page-link" on:click="{() => $page++}">▶</button>
         </li>
        <!-- Last page -->    
         <li class="page-item {$page >= total_page - 1 && 'disabled'}">
            <button class="page-link" on:click="{() => $page = total_page - 1}">▶▶</button>
         </li>
     </ul>
</div>