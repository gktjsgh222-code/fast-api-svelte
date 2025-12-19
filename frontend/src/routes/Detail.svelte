<script>
    import fastapi from "../lib/api";
    import Error from "../components/Error.svelte";
    import { push, link } from "svelte-spa-router"
    import moment from 'moment/min/moment-with-locales'
    import { is_login, username } from "../lib/store";
    import { marked } from "marked";
    import active from "svelte-spa-router/active";
    import { tick } from 'svelte'
    import Comments from "../components/Comments.svelte";
    moment.locale('ko')

    export let params = {}

    let question_id = params.question_id
    let question = {answers:[], voter:[], content:''}
    let content = ""
    let error = {detail:[]}
    let sort = "latest"
    let errorRef
    let textareaRef
    let animatingId = null

    function get_question() {
        fastapi("get", "/api/question/detail/" + question_id, {sort : sort}, (json) => {
            question = json
        })
    }

    $: sort && get_question();

    function post_answer(event) {
        event.preventDefault()

        let url = "/api/answer/create/" + question_id
        let params = {
            content : content
        }

        fastapi('post', url, params,
            (json) => {
                content = ''
                error = {detail:[]}
                get_question()
            },
            (err_json) => {
                error = err_json
            }
        )
    }

    function delete_question(question_id) {
        if(window.confirm("정말 삭제하시겠습니까?")) {
            let url = "/api/question/delete"
            let params = {
                question_id : question_id
            }

            fastapi('delete', url, params, (json) => {
                push('/')
            }, (err_json) => {
                error = err_json
            })
        }
    }

    function delete_answer(answer_id) {
        if(window.confirm("정말 삭제하시겠습니까?")) {
            let url = "/api/answer/delete"
            let params = {
                answer_id : answer_id
            }

            fastapi('delete', url, params, (json) => {
                get_question()
            }, (err_json) => {
                error = err_json
            })
        }
    }

    function vote_question(_question_id) {
        if(window.confirm("정말 추천하시겠습니까?")) {
            animatingId = _question_id

            let url = "/api/question/vote"
            let params = {
                question_id : _question_id
            }

            fastapi('post', url, params, (json) => {
                setTimeout(() => {
                   animatingId = null;
                   get_question();
                }, 300);
            },(err_json) => {
                error = err_json
            })
        }
    }

    function vote_answer(_answer_id) {
        if(window.confirm("정말 추천하시겠습니까?")) {
            animatingId = _answer_id

            let url = "/api/answer/vote"
            let params = {
                answer_id : _answer_id
            }

            fastapi('post', url, params, (json) => {
                setTimeout(() => {
                    animatingId = null;
                    get_question()
                }, 300)
            }, (err_json) => {
                error = err_json
            })
        }    
    }

    function increase_view_count() {
        fastapi("post", "/api/question/view/" + question_id, {}, (json) => {
            
        })
    }

    $: if(error) {
        tick().then(() => {
            errorRef?.scrollIntoView({ behavior: 'smooth', block: 'center' });
            //textareaRef?.focus();
        });
    }

    increase_view_count()
</script>

<div class="container my-3">
    {#if error}
        <div tabindex="-1" bind:this={errorRef}>
            <Error error={error} />
        </div>
    {/if}    
    <!-- Question -->
     <h2 class="border-bottom py-2">{question.subject}</h2>
     <div class="card my-3">
        <div class="card-body">
            <div class="card-text">{@html marked.parse(question.content)}</div>
            <div class="d-flex justify-content-end flex-column gap-3 align-items-end">
                <div class="badge bg-light text-dark p-2 text-start meta-box">
                    <div class="mb-2">작성자 : {question.user ? question.user.username : ""}</div>
                    <div>작성일시 : {moment(question.create_date).format("YYYY년 MM월 DD일 a hh:mm")}</div>
                </div>
                {#if question.modify_date}
                <div class="badge bg-light text-dark p-2 text-start meta-box">
                    <div>수정일시 : {moment(question.modify_date).format("YYYY년 MM월 DD일 a hh:mm")}</div>
                </div>
                {/if}
            </div>
            <div class="my-3">
                <button class="btn btn-sm btn-outline-secondary action-btn {$is_login ? "" : "disabled"}" class:vote-pop={animatingId === question.id} on:click={() => vote_question(question.id)}>👍 추천<span class="badge rounded-pill bg-success ms-1">{question.voter.length}</span></button>
                {#if question.user && $username === question.user.username}
                <a use:link href="/question-modify/{question.id}" class="btn btn-sm btn-outline-secondary action-btn">수정</a>
                <button class="btn btn-sm btn-outline-secondary action-btn" on:click={() => delete_question(question.id)}>삭제</button>
                {/if}
            </div>
        </div>
     </div>
     <div class="d-flex">
        <button class="btn btn-secondary ms-auto" on:click={() => push('/')}>목록으로</button>
    </div>


     <!-- Answer -->
      <h5 class="border-bottom my-3 py-2">💬 답변 : {question.answers.length} 건</h5>
      <div class="my-3 text-end">
        <button class="btn btn-sm btn-outline-secondary" on:click={() => {sort = "earliest"}}>오래된순</button>
        <button class="btn btn-sm btn-outline-secondary" on:click={() => {sort = "latest"}}>최신순</button>
        <button class="btn btn-sm btn-outline-secondary" on:click={() => {sort = "popular"}}>추천순</button>
      </div>
      {#each question.answers as answer}
      <div class="card my-3">
        <div class="card-body">
            <div class="card-text">{@html marked.parse(answer.content)}</div>
            <div class="d-flex justify-content-end flex-column gap-3 align-items-end">
                <div class="badge bg-light text-dark p-2 text-start meta-box">
                    <div class="mb-2">작성자 : {answer.user ? answer.user.username : ""}</div>
                    <div>작성일시 : {moment(answer.create_date).format("YYYY년 MM월 DD일 hh:mm a")}</div>
                </div>
                {#if answer.modify_date}
                <div class="badge bg-light text-dark p-2 text-start meta-box">
                    <div>수정일시 : {moment(answer.modify_date).format("YYYY년 MM월 DD일 hh:mm a")}</div>
                </div>
                {/if}
            </div>
            <div class="my-3">
                <button class="btn btn-sm btn-outline-secondary action-btn {$is_login ? "" : "disabled"}" class:vote-pop={animatingId === answer.id} on:click={() => vote_answer(answer.id)}>👍 추천<span class="badge rounded-pill bg-success ms-1">{answer.voter.length}</span></button>
                {#if answer.user && $username === answer.user.username}
                <a use:link href="/answer-modify/{answer.id}" class="btn btn-sm btn-outline-secondary action-btn">수정</a>
                <button class="btn btn-sm btn-outline-secondary action-btn" on:click={() => delete_answer(answer.id)}>삭제</button>
                {/if}
            </div>
        </div>
        <Comments answer_id={answer.id}/>
      </div>
      {/each}
      <!-- Create Answer -->
       <form method="post" class="my-3">
        <div class="mb-3">
            <textarea rows="10" bind:value={content} bind:this={textareaRef} class="form-control" disabled={$is_login ? "" : "disabled"}></textarea>
        </div>
        <div class="d-flex">
            <input type="submit" value="작성하기" class="btn btn-primary ms-auto {$is_login ? "" : "disabled"}" on:click="{post_answer}" />
        </div>
       </form>
</div>